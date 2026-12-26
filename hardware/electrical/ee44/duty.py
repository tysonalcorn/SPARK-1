"""Phase reconstruction, electrical domains and loaded rail test. Research only."""
from common import *
from itertools import product
from math import pi, sqrt, ceil
G=load('G43-frozen')
E=load('EE43-review')
parts=rows(G.read('studies/g43/results/joint_demand.csv'))
prior=rows(E.read('hardware/electrical/ee43/results/phase.csv'))
sched={r['phase']:float(r['seconds']) for r in prior if r['profile']=='stress'}
active={r['phase']:int(r['base_active']) for r in prior if r['profile']=='stress'}
baseline={r['phase']:float(r['rail_W']) for r in prior if r['profile']=='stress'}
write('inputs',[dict(file=n,sha256=h)for n,h in pins.items()])
# Maxima by joint, so simultaneous is an envelope. Catalog current basis remains uncertain.
torque=[]
for task in ['button','pull','pull_plus_vertical','extended']:
    for grip in [0,.25,.50]:
        group=[p for p in parts if p['task']==task and float(p['missing_gripper_kg'])==grip and (task!='extended'or float(p['payload_kg'])==.5)]
        for eff in [.52,.66]:
            for rpm in [0,.25]:
                cap=0
                for j,K,R,ir,imax in zip('SEW',[.096,.089,.05],[.33,.47,1.96],[5,3.6,2],[6.7,5,3]):
                    poses=[p for p in group if p['joint']==j]
                    t=max(float(p['demand_1p5_Nm']) for p in poses)
                    ref=float(poses[0]['catalog_at_2000rpm_Nm'])
                    i=t/(K*101*eff)
                    copper=3*i*i*R*1.30
                    w=(t*rpm/eff+copper)/.85+6
                    cap+=w
                    torque.append(dict(task=task,palm_kg=grip,eta=eff,rad_s=rpm,joint=j,n=len(poses),fails=sum(int(p['exceeds']) for p in poses),
                       Nm=t,G43_ref_Nm=ref,ratio=101,motor_Kt=K,ohm=R,supplier_A=ir,maximum_A=imax,hypothetical_Arms=i,
                       copper_W=copper,estimate_W=w,all_axes_plus_10W_grip_W=(cap+10 if j=='W'else '')))
assert next(r for r in torque if r['joint']=='E' and r['task']=='pull' and r['palm_kg']==.25)['fails']==37
write('joints',torque)
# Each entry is output watts at the labeled local rail. Idle cameras electrically inhibited, navigation remains live.
# name, parent, armed travel, scan, verified parked wait, final export, qualification ceiling.
loads=[
('Pi5 CPU','5',8,12,5,10,12),('SC1984 and HAT','5',1.5,4,.7,4,5),
('5V fans incl SC1148','5',2,2,2,2,2.5),('USB hub and link','5',2,2,2,2,3),
('D455','5',4.5,4.5,0,0,4.5),('C1 pair','5',2.6,2.6,2.6,2.6,8),
('range quadrants and IMU','5',6,6,6,6,10),('audio and status','5',1,1,1,1,4),
('export link only','5',0,0,0,4,5),
('Pi4 logic','5h',5,8,3.1,3.1,8),('eye camera','5h',2.5,2.5,0,0,2.5),
('iris RGB','5h',2.52,1.26,1.26,1.26,10.08),('mast ring','5h',.72,.72,.72,.72,7.2),
('head hub fan privacy','5h',1.5,1.5,1.5,1.5,2),('bounded gaze and pitch allowance','5h',3,4,0,0,24),
('Pilz pair','24',5,5,5,5,5),('controller','24',3.6,3.6,3.6,3.6,24),
('independent supervisors','24',6,6,6,6,10),('switching and witnesses','24',5,5,5,5,10)]
write('loads',[dict(item=v[0],domain=v[1],travel_W=v[2],scan_W=v[3],park_W=v[4],export_W=v[5],challenge_W=v[6])for v in loads])
def watts(rail,mode):return sum(v[mode]for v in loads if v[1]==rail)
def times(N=24):
    assert 3<=N<=24
    rev=ceil(N/4)
    n=N+rev
    legs=sched.copy()
    for tag in ['interroom','moving scan','quality check']:legs[tag]*=N/24
    for tag in ['door contact','door path','door sill','pivot']:legs[tag]*=n/30
    legs['door wait']=10*n+120
    legs['moving revisit']=180*rev
    legs['restart']=30*(3*n+21)
    legs['authorized export']*=(N*210+rev*180)/(24*210+6*180)
    return legs
assert max(abs(a-times()[t])for t,a in sched.items())<1e-6
# Full adverse schedule remains the reference. Short recovery only with no change to elapsed seconds.
def states(tag,case):
    scan=tag in ('moving scan','moving revisit')
    parked=tag in ('review','hold','isolate')
    docking=tag=='authorized export'
    stock=case=='retained'
    adverse=case in ('adverse','retained')
    profile=3 if scan else (5 if docking else (4 if parked else 2))
    arm=tag in ('door contact','extra contact','button','door path','door sill')
    arm_on=arm or tag=='door wait'
    # Two 360-degree turns/visit at 5 rpm, and a total of 12s per contact cycle and 6s per button.
    yaw={'moving scan':24/150,'moving revisit':24/180,'door contact':12/30,'extra contact':12/30,
         'button':6/20,'localize':24/300,'pivot':.3333333333333333}.get(tag,0.)
    if case=='scan_yaw':yaw=float(scan)
    if adverse:yaw=float(active[tag])
    if stock:profile=3
    # Warm motor stress for kinetic intervals. No holding-current assumption outside independent passive restraint.
    warm=(case in ('adverse','retained','scan_yaw'))
    motion=(3*(1.65/1.16)**2*2.69*(1.30 if warm else 1)+1.65*pi/6)/(.85 if warm else .9)
    drive=2.0
    if arm_on:
        if tag=='door wait':armW=50.
        elif tag=='button':armW=60.
        elif tag in ('door contact','extra contact'):armW=100.
        else:armW=80.
    else:armW=0.
    if case in ('guarded','scan_yaw','adverse','retained')and arm_on:armW=max(armW,118.)
    if adverse and arm_on:armW=180
    if stock and not arm_on:armW=30
    if case=='no_latch' and not arm_on:armW=50.
    # Direction reversal/restart contingency: bump only the 48 V reserve to keep 240 W rail equivalent.
    f=watts('5',profile)
    h=watts('5h',profile)
    s=watts('24',profile)
    if stock and docking:f+=4.
    eta5,eta24,etah,eta48=((.80,.81,.78,.82)if adverse else (.86,.87,.86,.88))
    overhead=10 if adverse else 5
    w24=s+h/etah
    if tag in ('start','restart'):
        rail=170 if tag=='start' else (240 if case!='short' else 120)
        armW=max(armW,rail-f-w24-drive)
    # All converters live. 2W minimum allocation at zero AM. Independent housekeeping plus drive idle.
    a48=armW+drive
    b=f/eta5
    c=w24/eta24
    d=max(2,a48/eta48)
    # average physical duty represented as separate on/off intervals in the nonlinear solver
    return dict(profile=profile,body5=f,head5=h,safety=s,c24=w24,arm48=armW,yaw=motion,
                yawfrac=yaw,base_drive_idle_W=drive,branch5W=b,branch24W=c,branch48offW=d,branch48onW=(a48+motion)/eta48,
                overhead=overhead,heat_off=b+c+d-f-h-s-a48,heat_on=b+c+(a48+motion)/eta48-f-h-s-a48-motion)
def loaded(P,V,R,D):
    i=2*P/(V-D+sqrt((V-D)**2-4*R*P))
    return i,V-D-i*R
def run(case,trip,R,D,V,offset=0,emit=False):
    wh=0; loss=0; yaw=0; peak=0; elapsed=0; act=0; maxheat=0;wharm=0
    for tag,t in trip.items():
        m=states(tag,case)
        elapsed+=t;act+=t*active[tag]
        y=m['yawfrac']
        yaw+=y*t;wharm+=m['arm48']*t/3600
        energy=0;vh=0;ph=0
        for key,fraction in [('off',1-y),('on',y)]:
            if fraction==0:continue
            watts_in=m['branch5W']+m['branch24W']+m['branch48'+key+'W']+m['overhead']+offset
            i,v=loaded(watts_in,V,R,D)
            energy+=V*i*t*fraction/3600
            loss+=(V*i-watts_in+m['heat_'+key])*t*fraction/3600
            peak=max(peak,i);ph=max(ph,i);vh=max(vh,watts_in)
            maxheat=max(maxheat,V*i-watts_in+m['heat_'+key])
        wh+=energy
        if emit:phases.append(dict(case=case,phase=tag,seconds=t,**m,peak_W=vh,peak_A=ph,Wh=energy))
    return dict(minutes=elapsed/60,active_h=act/3600,yaw_s=yaw,yaw_out_Wh=yaw*m['yaw']/3600,arm_Wh=wharm,
        pack_Wh=wh,loss_Wh=loss,max_distribution_loss_W=maxheat,max_A=peak,min_V=V-D-R*peak,if_all_internal_V=V-R*peak,
        traction_Wh=(elapsed*32+act*30)/3600,adverse_traction_Wh=(elapsed*42+act*61)/3600)
phases=[];whole=[];balance=[];narrow=[]
cases=['short','managed','guarded','scan_yaw','no_latch','adverse','retained']
for case in cases:
    for path,V,R,D in [('target',42,.15,.2),('existing',42,.35,1),('low_ocv',40,.35,1),('nominal',48,.15,.2)]:
        a=run(case,sched,R,D,V,emit=path=='target')
        whole.append(dict(case=case,path=path,oc_V=V,ohms=R,drop=D,**a))
        for k,(name,kg,x,y,z,n,c,p) in packs.items():
            for u in [.65,.75]:
                limit=40
                budget=.8*u*name
                energy=budget-a['pack_Wh']
                beta=energy/(a['minutes']/60)
                balance.append(dict(case=case,path=path,pack=k,usable=u,kg=kg,energy_Wh=a['pack_Wh'],dispatch_Wh=budget,
                    margin_Wh=energy,extra_source_avg_W=beta,minimum_rail_V=a['min_V'],rail_screen=int(a['min_V']>=limit),
                    headroom_nom_A=(n-a['max_A'])if n else 'unknown',thermal_unknown=1,access_unknown=1))
for case in cases:
    for path,R,D in [('target',.15,.2),('existing',.35,1)]:
        for n in range(3,25):
            a=run(case,times(n),R,D,42)
            for k,p in packs.items():
                narrow.append(dict(case=case,path=path,pack=k,rooms=n,revisits=ceil(n/4),minutes=a['minutes'],Wh=a['pack_Wh'],
                    margin=.60*p[0]-a['pack_Wh'],min_V=a['min_V'],traction_Wh=a['adverse_traction_Wh']))
write('phase',phases);write('whole',whole);write('dispatch',balance);write('rooms',narrow)
maxima=[]
for (case,path,k)in product(cases,['target','existing'],packs):
    q=[t for t in narrow if(t['case'],t['path'],t['pack'])==(case,path,k)]
    def highest(sub):return max([r['rooms']for r in sub]+[0])
    ok=[t for t in q if t['margin']>=0]
    maxima.append(dict(case=case,path=path,pack=k,energy_max_rooms=highest(ok),energy_and_40V=highest([t for t in ok if t['min_V']>=40]),
        complete_margin=q[-1]['margin'],elapsed_min=q[-1]['minutes'],nominal_recharge_needed_Wh=max(0,-q[-1]['margin']/.60)))
write('frontier',maxima)
print('24 rooms, 6 revisits, 3 rides, 111 restarts, no release')
for a in whole:
    if a['path']=='target':print(a['case'],*[round(a[t],2)for t in ('pack_Wh','arm_Wh','yaw_out_Wh','max_A','min_V','loss_Wh')])
