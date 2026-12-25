"""S35 sensitivity screens. Python 3.12 with numpy, scipy. All release flags are zero."""
import csv,sys,math,hashlib
from pathlib import Path
from math import sqrt,tan,radians,pi
import numpy as np
from scipy.spatial import ConvexHull
D=Path(__file__).resolve().parent
Q,E,G,OUT=map(Path,sys.argv[1:])
def read(f,h=''):
    if h:assert hashlib.sha256(f.read_bytes()).hexdigest()==h,f
    with f.open()as fp:return list(csv.DictReader(fp))
def save(k,a):
    with (OUT/(k+'.csv')).open('w')as fp:
        w=csv.DictWriter(fp,list(a[0])+['release'],lineterminator='\n')
        w.writeheader()
        for r in a:w.writerow({i:round(v,7) if isinstance(v,(float,np.floating))else v for i,v in r.items()}|dict(release=0))
cases=read(Q/'masses.csv','a9da74267fb82d73ef09ccb9c9e5fc372e3e0110079f247b332934af5062f182')
changes=read(OUT/'changes.csv')
ee=read(E/'integrated.csv','29ac488730c69337c7ded492d482db7279709d00f9aa54c659ebfff60c52a293')
g36=read(Q/'delta.csv','44dc17b96db861e2c68d32bb59784f1a4de1b59ce77c425327cb8f8ab480f2e5')
added=sum(float(r['kg'])for r in changes if r['role']!='service')
assert len(g36)==48
inc=added+float(g36[0]['net_add_kg'])
print('kg over G36, over G35',added,inc,flush=True)
# Primary tongue is referenced to the crossmembers. The two external cheeks and
# their footing are independent of both crossmembers. No coplanarity assumption in
# the separate one-path challenges. 3 mm inset keepout on tongue and shoe edges.
zones={'heel':(-108,-78,-66,66),'rear':(-38,-22,-88,88),'front':(18,34,-88,88),
       'stem':(44,101,-26,26),'wings':(103,562,-39,39),'left':(85,571,83,90),'right':(85,571,-90,-83)}
A={'stem','wings'}
B={'left','right'}
modes={'all':set(),'primary off':A,'common bench lost':B,'left catch lost':{'left'},
       'right catch lost':{'right'},'front lip lost':{'front'},'rear lip lost':{'rear'},
       'both paths lost':A|B,'common bench and front lip lost':B|{'front'}}
checks=[]
for mode,lost in modes.items():
    results={}
    for dx in range(406):
        points=[]
        for label,(x0,x1,y0,y1)in zones.items():
            if label in lost:continue
            lo=max(x0,dx-112)
            hi=min(x1,dx+132)
            if hi-lo>1.e-8:points.extend([(x,y) for x in (lo,hi)for y in (y0,y1)])
        eq=ConvexHull(points).equations if len(points)>2 else None
        for item in cases:
            W=float(item['gravity_N'])
            x,y,z=[float(item[k])for k in 'xyz']
            tol=3+abs(z-249)*tan(radians(1))
            for kind,(fx,fy,h) in {'no perturbation':(0,0,0),'guided':(20,5,56),'side upset':(20,15,56),'snag':(20,25,121)}.items():
                if eq is None:m=-1.e9
                else:
                    ext=np.array([fx,fy])*h/W+(tol if h else 0)
                    m=min(-eq[:,2]-eq[:,:2]@np.array([x+dx,y])-abs(eq[:,:2])@ext)
                a=results.setdefault(kind,dict(load=kind,fault=mode,checks=0,unsupported=0,missing_contact=0,min_mm=1.e9,station=0,payload=''))
                a['checks']+=1;a['unsupported']+=int(m<=0);a['missing_contact']+=int(eq is None)
                if eq is not None and m<a['min_mm']:a.update(min_mm=m,station=dx,payload=item['stage'])
    checks.extend(results.values())
save('support',checks)
for r in checks:
    if r['load']=='guided':print(r['fault'],r['unsupported'],r['min_mm'])
# 0.5 mm Euler beam strips. Use minimum rectangles only, no stiffness credit
# for the top flange, ears, fixity or belt. Load and reaction centers in mm.
tongue=next(r for r in changes if r['id']=='tongue')
wg=float(tongue['kg'])*9.80665
xg=float(tongue['center'].split()[0])
def calc(left,right,load_x,payload,scale,gap):
    r=np.arange(left+.25,565,.5)
    E=68000.
    I=np.where(r<41,58*22**3/12,np.where(r<100,58*32.7**3/12,50*46.7**3/12))
    z=np.where(r<41,11,np.where(r<100,16.35,23.35))
    def influence(x):
        return np.where(r<right,(x-right)*(r-left)/(right-left),np.maximum(x-r,0))
    f=payload*scale
    a=wg*scale
    M=f*influence(load_x)+a*influence(xg)
    reaction=(f*(load_x-right)+a*(xg-right))/(right-left)
    comp=M/(E*I)
    def sag(x):return .5*sum(comp*influence(x))+gap*(x-right)/(right-left)
    # Upper-bound cross rail reaction assignment to one outside pilot.
    seat=f+a+reaction
    shear=seat/(pi*14**2/4)
    bearing=seat/(14*6)
    # Rear roof as an 8 x 32 strip simply supported on both cheeks, all force centrally.
    roof_moment=reaction*58.7/4
    roof_depth=246-238.1
    cap=roof_moment*6/(32*roof_depth**2)
    # Front support center web, simplified 24 mm deep by 36 wide.
    support=seat*230/4*6/(36*24**2)
    return dict(rear=left,front=right,load_X=load_x,force_N=payload,load_multiplier=scale,roof_play_mm=gap,
        hold_down_N=reaction,seat_N=seat,peak_bending_MPa=max(M*z/I),roof_MPa=cap,
        support_MPa=support,pilot_shear_MPa=shear,pilot_bearing_MPa=bearing,
        sag_mm=sag(load_x),tip_mm=sag(555),contacts_backup=int(sag(load_x)>.2))
table=[]
for left,right in [(-62,62),(-46,46),(-76,76)]:
    for X in [188,305,448.115,537]:
        for scale in [1,3]:
            for gap in [0,.1,.25]:
                table.append(calc(left,right,X,float(cases[-1]['gravity_N']),scale,gap))
save('service-load',table)
print('service maxima',[(k,round(max(r[k]for r in table),3))for k in ('hold_down_N','seat_N','peak_bending_MPa','roof_MPa','support_MPa','sag_mm')])
# A loss of the bench or of the central tongue changes the vertical support
# equilibrium. Neither projected area nor a positive static result proves capture.
# Challenge an 8 mm-wide local patch and 2x stress concentration explicitly.
local=[]
for t in table:
    if t['roof_play_mm']!=.1:continue
    for patch in [8,16,32]:
        for K in [1,2]:
            stress=t['roof_MPa']*K*32/patch
            local.append({k:t[k]for k in ('rear','front','load_X','load_multiplier')}|dict(width_mm=patch,K=K,stress_MPa=stress,exceeds_120=int(stress>120)))
save('contact',local)
# Dimensional challenge at 405 mm transfer, shoulder socket and front bearing
# tolerances subtract from nominal side engagement and amplify vertical drop.
fit=[]
for y in [0,.1,.2,.35]:
    for a in [0,.04,.08,.10,.15,.2,.25]:
        for z in [-.2,-.1,0,.1,.2]:
            v=tan(radians(a))*158
            span=.35-y-v
            fit.append(dict(shift_y_mm=y,tilt_deg=a,relative_height_mm=z,lateral_left_mm=span,
                pitch_roof_left_mm=.1-z-v,pitch_lower_left_mm=.4+z-v,
                all_positive=int(min(span,.1-z-v,.4+z-v)>0)))
save('registration',fit)

# Reproduce EE34 from its signed-off input table. New sectors are sensitivities.
aux=1.3/.85+5
rows=[r for r in ee if r['kind']=='cassette' and r['duty']=='onestart' and float(r['aux_W'])>6]
assert len(rows)==48
ref=read(G/'mission.csv','01497777a84d935e6402345d1aae0b380e60583384fdfb0e3ac1d13c28bd4bbd')
def amps(v,r,p):
    return 2*p/(v+sqrt(v*v-4*r*p))
def power(v,u,d,rail=23.37,eff=.84):
    sub=amps(rail,.1,d)
    supply=u+rail*sub/eff
    i=amps(v,.205,supply)
    voltage=v-.205*i
    down=i-15/voltage
    limit=min(9.94,(v-23)/.205)
    raw=limit*(v-.205*limit)
    return supply,i,voltage,down,raw-supply,rail-.1*sub
def phases(kg,n,lifts,revisits,delay,wait,export,rail=23.37):
    reset=30 if delay else 10
    powerby=dict(boot=150,restart=220 if delay else 150,export=60,secure=60)
    for mode,u,w in [('roll',116,kg*85/64.33761744),('hold',116,0),('contact',233.888589,0)]:
        powerby[mode]=25.6*power(25.6,u+aux,w,rail)[1]
    gb=(n*210+revisits*180)*(848*480*4*15+2*5000*16+20000)*1.15/1.e9
    seq=[('boot',180,'boot'),('localize',300,'hold'),('corridors',n*60,'roll'),
        ('permitted door contacts',n*60,'contact'),('door waits',10*(n+revisits),'hold'),
        ('room capture',150*n,'roll'),('coverage and compute',60*n,'hold'),
        ('elevator approach',60*lifts,'roll'),('ordinary buttons',40*lifts,'contact'),
        ('wait and elevator',lifts*(360 if delay else 120),'hold'),('exit localization',60*lifts,'roll'),
        ('revisits',180*revisits,'roll'),('repeat doors',60*revisits,'contact'),
        ('grant restarts',2*(n+lifts+revisits)*reset,'restart'),('unexpected wait',60*wait,'hold'),
        ('planned retreat',480,'roll'),('review',300,'hold'),
        ('opt-in export at 60 MBps',gb*1000/60 if export else 0,'export'),('isolate',120,'secure')]
    return [(name,t,powerby[mode],powerby[mode]*t/3600)for name,t,mode in seq]
def energy(k,*args):return sum(q[3]for q in phases(k,*args))
profiles={'regular A':(12,1,2,False,0,False),'regular B':(12,2,1,False,0,False),
          'delayed A':(8,0,2,True,0,False),'delayed B or C':(8,2,2,True,0,False),
          'delayed B or C plus 30 min':(8,2,2,True,30,False),
          'delayed B or C plus 30 min and export':(8,2,2,True,30,True),
          'delayed B or C six revisits':(8,2,6,True,0,False),
          'one start delayed 24 rooms':(24,3,6,True,0,False)}
logs=[];powerlog=[];day=[];tyres=[]
for j,r in enumerate(rows):
    kg0=float(r['kg']);kg=kg0+inc
    assert abs(energy(kg0,24,3,6,True,0,False)-float(r['Wh']))<.00015
    for key,args in profiles.items():
        seg=phases(kg,*args)
        wh=sum(t[3]for t in seg)
        day.append(dict(case=j,scenario=key,kg=kg,min=sum(t[1]for t in seg)/60,Wh=wh,
             rated_Wh=720,usable_Wh=540,reserve_Wh=108,dispatch_Wh=432,margin_Wh=432-wh,
             capacity_only=int(wh<=432),comparison_48V_Wh=energy(kg,*args,48)))
        if j in (0,47):
            logs.extend(dict(case=j,scenario=key,phase=k,seconds=t,source_W=w,Wh=e) for k,t,w,e in seg)
    for v in [24,25.6,29.4]:
        for rail in (23.37,48):
            for mode,u,d in [('standby',116,0),('roll',116,kg*85/64.33761744),('park contact',233.888589,0),('overlap veto',233.888589,kg*85/64.33761744)]:
                w,a,b,c,f,m=power(v,u+aux,d,rail)
                powerlog.append(dict(case=j,kg=kg,rail_V=rail,state=mode,E_V=v,traction_W=d,raw_W=w,total_A=a,
                  terminal_V=b,limiter_A=c,controller_V=m,net_W=f,reduction_for_DC_W=max(0,-f),
                  electrical_only=int(f>=0 and d<=85 and mode!='overlap veto')))
    # Conservative lateral moment on drive line, side bias with no contribution
    # of supports to side moment. Deceleration bound is a sensitivity only.
    c=ref[int(r['G35_row0'])]
    assert abs(float(c['kg'])-float(r['original_kg']))<.0001
    for y in (abs(float(c['y']))+6,50):
        for frac in (.5,.6,.7):
            for name,rad,track,torque in [('WD140',.0705,.236,10.63),('MW250 study',.060,.244,16)]:
                for h in (.003,.00635):
                    arm=sqrt(rad**2-(rad-h)**2)
                    W=kg*9.80665
                    high=.5*W*(frac+y/(1000*track))
                    low=.5*W*(frac-y/(1000*track))
                    step=1.5*high*(arm+.055*rad)
                    angle=math.radians(2)
                    slope_stop=kg*.35+W*math.sin(angle)+22.2
                    near=.5*(slope_stop+22.2*.31/track)
                    axle_adj=1.5*slope_stop*rad
                    # Independent one-side brake at rest cannot balance yaw by itself.
                    tyres.append(dict(case=j,kg=kg,model=name,y_mm=y,share=frac,lip_mm=h*1000,heavy_N=high,light_N=low,
                       step_Nm=step,continuous_ref_Nm=torque,exceeds_cont=int(step>torque),
                       step_mu_ideal=arm/(rad-h)+.055,light_stop_mu=near/low,
                       uphill_contact_stop_Nm=near*rad*1.5,one_line_force_only_Nm=axle_adj,
                       one_line_residual_yaw_Nm=slope_stop*track+22.2*.31))
save('energy',day);save('phases',logs);save('power',powerlog);save('contact-drive',tyres)
for key in profiles:
    rec=[r for r in day if r['scenario']==key]
    print(key,*[round(f(r['Wh']for r in rec),3) for f in (min,max)],sum(t['capacity_only']for t in rec))
for rail in (23.37,48):
    rec=[r for r in powerlog if r['state']=='roll' and r['E_V']==25.6 and r['rail_V']==rail]
    print('DC rolling',rail,[(k,min(r[k]for r in rec),max(r[k]for r in rec))for k in ('total_A','reduction_for_DC_W')])
# Nominal machining bill is an independent alternative. Sketch and verify the
# true changes by stock length and removed positions before placing any order.


# Kinematics and anchorage of one independent external support. Signed reactions
# solve the three rigid-body equilibrium equations. Negative means pullout.
benchrows=read(OUT/'anchor-items.csv')
catch=read(Q/'catch.csv','283af816d116c2fe88e9c2d76b926e7adfd7d0619329977a8cb33fee9d1ee2ea')
anchor=[]
for section,xset,yset,Dnom,proof,grip in [('column',(363,519),(101,123),8,35500,17.05),('sole',(334,559),(86,161),10,56300,20.95)]:
    points=[(x,y) for x in xset for y in yset]
    for bad in [-1,0,1,2,3]:
        keep=np.array([q for i,q in enumerate(points)if i!=bad])
        mat=np.vstack((np.ones(len(keep)),keep.T))
        for c in catch:
            for sign,direction in [(x,y)for x in (-1,1)for y in (-1,1)]:
                reach=float(c['reach'])
                x=313-reach
                # Entire moving impact on one wing. 150 N provisional allowance
                # for one unloaded side of the catch stand, foot and its rail.
                W=float(c['N'])
                lateral=25*sign
                axial=20*direction
                rhs=[W+150,W*x+150*445+axial*345,W*87+150*112+lateral*345]
                h=np.linalg.lstsq(mat,rhs,rcond=None)[0]
                assert np.max(abs(mat@h-rhs))<1.e-6
                worst=min(h);high=max(h)
                stress=2*max(-worst,0)/(.5*pi*(Dnom-1.6)*grip)
                area=pi/4*(19.05**2-12.7**2)
                I=pi*(19.05**4-12.7**4)/64
                Pcr=pi**2*68000*I/(2*183.95)**2
                k=area*68000/183.95
                stretch=(high-worst)*220/(200000*36.6)
                anchor.append(dict(group=section,missing_index=bad,stations=len(keep),reach=reach,drop_mm=c['gap'],sense=sign,axial_sign=direction,
                    reaction_peak_N=high,pullout_N=max(0,-worst),twice_pull_to_proof=max(0,-2*worst)/proof,
                    twice_pull_thread_MPa=stress,column_compression_MPa=high/area if section=='column'else '',
                    euler_N=Pcr if section=='column'else '',column_settle_mm=high/k if section=='column'else '',
                    compliance_screen_mm=stretch if section=='column'else '',load_x=x))
save('foundations',anchor)
for k in ('column','sole'):
    group=[r for r in anchor if r['group']==k]
    print('anchor',k,[round(max(x[t]for x in group),4)for t in ('reaction_peak_N','pullout_N','twice_pull_to_proof','twice_pull_thread_MPa')])
# Stop contact sensitivity. One screw takes the whole axial event, no friction.
fasten=[]
for speed in [10,30,60]:
    for stop in [.1,.25,.5,1]:
        for root in [6.47,8]:
            # Peak of a triangular force-versus-travel profile plus a 20 N pull.
            F=float(cases[-1]['kg'])*(speed/1000)**2/(stop/1000)+20
            fasten.append(dict(speed_mm_s=speed,stopping_mm=stop,root_mm=root,force_N=F,
                shank_shear_MPa=4*F/(pi*root**2),root_bending_MPa=32*F*24/(pi*root**3),
                lip_bearing_MPa=F/(2*14),pull_lock_shear_MPa=4*F/(pi*6.47**2)))
save('stop-sensitivity',fasten)
# Plausible sensitivity, not verified sensor power. No mass credit for holes
# with no mass estimate. A second case reserves 500 g and 5 W for interfaces.
study=[]
for extraKg,extraW in [(0,0),(.162144,0),(.662144,5)]:
    for j,r in enumerate(rows):
        kg=float(r['kg'])+inc+extraKg
        drive=kg*85/64.33761744
        start_aux=aux
        aux=start_aux+extraW
        for key in ('regular A','delayed B or C','delayed B or C plus 30 min and export'):
            wh=energy(kg,*profiles[key])
            w,a,b,c,f,m=power(25.6,116+aux,drive,48)
            study.append(dict(case=j,increment_kg=extraKg,extra_W=extraW,scenario=key,kg=kg,traction_W=drive,
                              Wh=wh,margin_Wh=432-wh,comparison_48V_A=a,source_deficit_W=max(0,-f)))
        aux=start_aux
save('sensor-budget',study)
# R36. Additional path time only if the original corridors and waits exclude that segment.
fit=read(OUT/'sensor-state.csv')
bb=[list(map(float,q['bounds'].split())) for q in fit]
aft=min(t[0]for t in bb)
nose=max(t[3]for t in bb)
print('extents',aft,nose)
length=max(630.,nose-aft)
door=(2*math.hypot(900,100)+length+100)/60
lift=(length+100)/60
# Only the incremental body flight, zero where already accounted. No time for extra rotations.
extended=[]
for i,q in enumerate(rows):
    for gain in (0,.162144,4.162144):
        kg=float(q['kg'])+inc+gain
        drive=kg*85/64.33761744
        for key in ('regular A','regular B','delayed A','delayed B or C','delayed B or C plus 30 min and export'):
            args=profiles[key]
            n,lifts,repeat=args[:3]
            base=energy(kg,*args)
            wp=25.6*power(25.6,116+aux,drive)[1]
            for mode,qdoor,qlift in [('included',0,0),('one return',2,0),('door only',2*(n+repeat),0),('all incremental',2*(n+repeat),2*lifts)]:
                t=qdoor*door+qlift*lift
                wh=base+t*wp/3600
                extended.append(dict(case=i,increment_kg=gain,kg=kg,profile=key,allocation=mode,door_s=door,elevator_s=lift,
                    extra_s=t,source_roll_W=wp,rated_Wh=720,remaining_Wh=432-wh,required_nominal_Wh=wh/.60,
                    live_draw_A=wp/25.6,power_ceiling_W=85,need_drive_W=drive,capacity_only=int(wh<=432)))
save('circulation',extended)
for k in (0,.162144,4.162144):
    print('crossings',k,[sum(q['capacity_only']for q in extended if q['increment_kg']==k and q['profile']==p and q['allocation']=='all incremental') for p in list(profiles)[:4]])
# New WC calculation includes half the whole vehicle drag at each propelled wheel.
# Demand is a sensitivity, not a rated torque available at 9.55 rpm.
steps=[]
for i,q in enumerate(rows):
    c=ref[int(q['G35_row0'])]
    for gain in (.162144,4.162144):
        kg=float(q['kg'])+inc+gain
        W=kg*9.80665
        for frac in (.5,.7,.9):
            for name,R,T,rated in [('MW250',.060,.244,16),('WD140',.0705,.236,10.63)]:
                for y in (abs(float(c['y']))/1000+.006,.05):
                    for which,den in [('shared moment',frac*T+(1-frac)*.171),('driven reaction only',frac*T)]:
                        H=W*frac*.5*(1+y/den)
                        b=R-.00635
                        a=math.sqrt(R**2-b**2)
                        Nm=1.5*(H*a+W*.055*R/2)
                        mu=(a+.055*b)/(b-.055*a)
                        steps.append(dict(case=i,increment_kg=gain,kg=kg,share=frac,model=name,halftrack=T,y_m=y,balance=which,
                           heavy_N=H,whole_drag_Nm=Nm,drive_ref_Nm=rated,margin_Nm=rated-Nm,
                           rpm=60*.06/(2*pi*R),local_mu_screen=mu,
                           required_tangential_ratio=Nm/(1.5*H*R),contact_and_drive_release=0))
save('whole-drag',steps)
for k in (.162144,4.162144):
    print('whole drag',k,[(model,frac,round(max(x['whole_drag_Nm']for x in steps if x['model']==model and x['share']==frac and x['increment_kg']==k),2))for model in ('MW250','WD140')for frac in (.5,.7,.9)])
