"""Additional integration audits. Keep the configuration, duty and handling tests distinct."""
from base import *
from itertools import product,permutations
from collections import Counter,defaultdict
def csvtable(k):return read(O/(k+'.csv'))
aud=[];shift=[];release=[];stairs=[];mount=[];haul=[];table=[]
# Per island two series contactors. One pair is within drive protection growth.
for c in 'ABC':
 L=[r for r in csvtable('mass')if r['case']==c];dim=[r for r in csvtable('dims')if r['case']==c]
 nd=3 if c=='C'else 2
 # The 2.10 kg allowance already covers one D pair. Upper and second D hardware missed in lower bound.
 # Evaluate nominal lower bound against all unresolved margin, without adding the same pair twice.
 for count in [0,2*(nd-1)]:
    m=sum(float(r['kg'])for r in L)+.46*count
    x,y,z=[(sum(float(r['kg'])*float(r[h])for r in L)+.46*count*a)/m for h,a in zip('xyz',[0,0,420])]
    f=(x+202)/378;r=.5-y/472
    for kind,rf in [('bilinear',max(f,1-f)*max(r,1-r)),('limiting',min(max(f,1-f),max(r,1-r)))]:
        T=1.5*m*9.80665*(rf*math.sqrt(.00635*(.135-.00635))+.055*.0675)
        shift.append(dict(case=c,GX11_beyond_D_allowance=count,kg=m,x=x,y=y,z=z,corner=kind,fraction=rf,lip_Nm=T,margin_Nm=23.6-T))
 for space,span in [('central',(72,154,138)),('spare_by_AM',(58,150,150))]:
    for size in [(60,80,104),(70,90,134)]:
        fits=max(math.prod(int(a/b)for a,b in zip(span,t))for t in permutations(size))
        mount.append(dict(case=c,zone=space,bin=raw(span),reference=raw(size),uniform_axis_grid=fits,required_total=nd*2,terminal_bend_unknown=1))
 for g in sorted({r['group']for r in dim if r['group']in ['U0','D0','D1']}):
    sel=[r for r in dim if r['group']==g]
    m=sum(float(r['kg'])for r in sel)
    center=sum(float(r['kg'])*abs(sum(map(float,r['aabb'].split()[1::3]))/2)for r in sel)/m
    edge=379 if c=='B'and g=='D0'else 339
    for travel,loss in product([0,40,75,90,100,125,180,255],[0,1]):
        # 230 mm receiving bed from outer lip, independently restrained support required
        limit=edge if loss else edge+230
        haul.append(dict(case=c,group=g,kg=m,travel_mm=travel,receiver_lost=loss,cart_cg=center+travel,static_support_edge=limit,
              projected_margin=limit-center-travel,runback_or_tilt_qualified=0,each_single_lock_min_N_at_2g=m*2*9.80665))
 for s in (.35,1):
    for axis in ('roll','pitch','yaw'):
        for g,x,y,z in [('B30',416,150,100)]+([('GC2_LT',380,190,367)]if c=='B'else[]):
            d=math.radians(s)
            rx={'roll':0,'pitch':z,'yaw':y}[axis]*math.sin(d)
            rz={'roll':y,'pitch':x,'yaw':0}[axis]*math.sin(d)
            # Conservative pivot at edge, plus 2 mm simultaneous tool translation
            aud.append(dict(case=c,envelope=g,angle=s,axis=axis,x_forward=3-2-rx,x_aft=6-2-rx,roof=6-2-rz,
                            deck_bridge_qualified=0))
 # Thermal and power stress with isolated units. No unloaded coil allowance doubles.
 for p,w,b in product((28,50,85,145,320,420),(0,14,20),(0,1)):
    coils=(4*w+nd*2*1.4)/.85
    motion=4*23.6*.06/.0675/.85*b
    release.append(dict(case=c,phase_W=p,wheel_coil_choice_W=w,all_at_23p6Nm=b,coils_input_W=coils,mechanical_input_W=motion,
                         remaining_W=p-coils-motion,DC24_output_after_coils_W=300-4*w-nd*2*1.4,
                         coil_pickup_only_A=nd*2,coil_pickup_only_W=nd*2*24))
# A separate shut-down and restarted attended desk export, traction remains hard locked.
for c in 'ABC':
 for mode,(e,r) in product(['warm','stress'],[(42,.15),(45,.10),(48,.04)]):
    seq=[t for t in csvtable('legs')if t['case']==c and t['mode']==mode and t['route']=='late'and t['n']=='3'and float(t['Uoc'])==e and t['growth']=='10'and t['extra_coil']=='14']
    work=[t for t in csvtable('stages')if t['mode']==mode and t['route']=='late'and t['n']=='3'and t['j']=='3']
    def charge(t):
        p=float(t['U_W'])+10;a=e-.2;return float(t['s'])/3600*2*p/(a+math.sqrt(a*a-4*r*p))
    service=[t for t in work if t['stage']in ['review','authorized export']]
    off=[t for t in work if t['stage']in ['start','isolate']]
    ah=sum(map(charge,service));extra=sum(map(charge,off))
    U=[float(t['U_Ah'])for t in seq];U[-1]-=ah;U.append(ah+extra)
    H=[float(t['minutes'])for t in seq];H[-1]-=sum(float(t['s'])/60 for t in service);H.append(sum(float(t['s'])/60 for t in service+off))
    # Capacity on the traction side remains conservative, including prior export watts.
    D=[float(t['D_Ah'])for t in seq]+[0]
    dur=[max(u/3.75,d/(8 if c=='B'else 3.75))*60+30 for u,d in zip(U,D)]
    wait=sum(max(0,dur[i]-H[i+1])for i in range(2))
    for j in range(4):
        table.append(dict(case=c,mode=mode,Uoc=e,stage=j+1,U_Ah=U[j],D_bound_Ah=D[j],minutes=H[j],margin18_Ah=18-max(U+D),
            margin15p6_Ah=15.6-max(U+D),all_precharged_min=sum(H)+90,two_sets_min=sum(H)+90+wait,
            recharge_attended_min=sum(H)+90+sum(dur[:3]),extra_desk_start_stop_Ah=extra))
# Voltage corridor under matched 40 V and additional 5% current margin. No measured clamp.
for k,limit,R,cut,num in [('B30',40,.15,40,4),('GC2-recommended',45,.05,44.8,4),('GC2-maximum',100,.05,44.8,4),('B30-pair',40,.15,40,2)]:
 for oc in ([42,45,48,54.6]if 'B30'in k else[47,49,51.2,57]):
    for margin in [1,.95]:
        curr=max(0,min(margin*limit,(oc-.2-cut)/R))
        v=oc-.2-R*curr
        watts=min(curr*v,2000 if 'B30'in k else 1e5)
        stairs.append(dict(pack=k,OC=oc,cap_multiplier=margin,amp_limit=curr,bus_V=v,source_W=watts,
                           available_per_wheel_mech_W=(watts-150*num/4)*.72/num))
for k,v in [('enclosures',mount),('contactors',shift),('thermal',release),('handling',haul),('relief',aud),('desk',table),('budget',stairs)]:write(k,v)
assert all(int(q['clashes'])==0 for q in csvtable('checks'))
print('nominal pair tests',sum(int(q['tested'])for q in csvtable('checks')))
