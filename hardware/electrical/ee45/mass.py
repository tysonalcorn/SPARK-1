"""Traceable replacement ledger and support sensitivities. No rated joints."""
from common import *
from itertools import product
import cmath
s=read('installed44');grow=read('growth44')
assert len(s)==1976 and len(set(x['id']for x in s))==len(s)
assert len(grow)==9
new=data((out/'new-parts.csv').read_bytes())
def vec(items):
    kg=sum(t[0]for t in items)
    return [kg]+[sum(t[0]*t[i]for t in items)/kg for i in range(1,4)]
def take(r,m='mid'):return (float(r[m+'_g'])/1000,*[float(r[x])for x in 'xyz'])
def tuple4(t,k='grams'):return (float(t[k])/1000,*[float(t[x])for x in 'xyz'])
def reason(r):
    n=r['id'];lot=r['module']
    if lot=='02-carriers':return 'OEM arithmetic excludes old drive'
    if lot=='L21':return 'replace with entire L22'
    if lot=='06-arm'or n.startswith(('trim_forearm','bezel_bar_','bezel_arm_')):return 'G44 includes trim'
    if lot=='added protected volume'or n.startswith('side_liner_') or n=='B60_volume':return 'replace with EE45'
    if r['notes']in ('E-UA','E-UB','E-UL-US','E-UM'):return 'replace regulator comparison'
    return 'retain'
retained=[r for r in s if reason(r)=='retain']
retire=[dict(id=r['id'],module=r['module'],mid_g=r['mid_g'],treatment=reason(r))for r in s]
write('occurrences',retire)
for n in ('low','mid','high'):
    old=vec([take(r,n)for r in s+grow if r['module']!='02-carriers']+[(60,0,0,103)])
    check=next(a for a in read('load44')if a['reference']=='Hermes_arithmetic'and a['scenario']==n and a['growth']=='1'and a['pose']=='parked_empty')
    assert abs(old[0]-float(check['kg']))<.0001 and abs(old[3]-float(check['z_mm']))<.001
L=[tuple4(q,'g')for q in read('centres')]
assert abs(vec(L)[0]-4.751543942)<1e-6
current=[tuple4(t)for t in new]
def moving(r):return r['module']=='added cassette'and reason(r)=='retain'
case=[take(r)for r in retained if moving(r)]+current
w,x,y,z=vec(case)
surv=[]
for n in [1,2,3]:
    force=11.1*9.80665*n;length=178.5
    for members in (1,2):
        F=force/members
        moment=F*length/4
        I=12*7**3/12
        surv.append(dict(g_multiplier=n,stops=members,case_kg=w,cg_x=x,cg_y=y,cg_z=z,neutral_travel=210-x,
                    adverse_travel=200-x,unsupported_moment_1g_Nm=w*9.80665*.049,push_N=force,
                    axial_force_per_screw=F/2,center_MPa=moment*3.5/I,d_mm=F*length**3/(48*69000*I)))
write('closure',surv)
# Each base row retains its actual S44 comparison coordinates. G44 moving centroid is pose-specific.
module=[];results=[];shift=[]
posed=read('pose_change')
def compute(n,layout,deck,secondary,variant):
    a='adverse'if n=='high'else 'planning'
    gt=next(r for r in read('final_tasks') if r['estimate']==a)
    movable=float(gt['moving']);fixed=float(gt['arm_total'])-movable
    p={};delta={'mid':1,'low':.9,'high':1.1}[n]
    p['OEM body comparison']=[(60,0,0,103)]
    set_z=127.5 if deck=='elevated'else 0
    # Lift whole carrier, mounting elements and cover as one hypothetical group, not just the pack.
    for r in retained:
        kg,x,y,z=take(r,n)
        if r['module'] in ('added guide','03-battery','added cover','added keeper','added cassette'):
            z+=set_z
        p.setdefault(r['module'],[]).append((kg,x,y,z))
    p['EE45 replacement']=[(kg,x,y,z+set_z)for kg,x,y,z in current]
    p['L22'] = L
    p['G44 fixed']=[(fixed,-12.6,-265,930)]
    # RSD panel comparison centers are gauges, no installation credit.
    if layout=='panel':AM=1.45
    elif layout=='brick':AM=.22+.40
    else:AM=1.19
    p['supply proxies']=[(AM,0,-65,540),(.73,0,55,540),(.29,0,55,595)]
    p['power bracket']=[(.260*.215*.003*2700,0,0,513)]
    p['S44 growth']=[take(r,n)for r in grow]
    # Explicit function overlap credit against only the wiring line. Grip and trim are already in G44.
    wire=sum(float(r['mass_kg'])for r in read('arm_mass')if r['elbow']=='80'and r['estimate']==a and r['id']in ('upper_wires','fore_wires'))
    p['arm harness overlap']=[(-wire,0,0,540)]
    p['neck growth']=[(.50,0,0,920)]
    p['controller and supporting hardware']=[(1,0,0,500),(.30,0,0,525)]
    if variant=='extra_plate':p['independent full heat plate']=[(.254*.254*.009525*2700,0,0,920)]
    if secondary:p['isolated N10 and new support']=[(2.80,0,0,460),(.65,0,0,480)]
    if layout=='panel' and deck=='low' and not secondary and variant=='working':
        for k,t in p.items():
            kg,x,y,z=vec(t);module.append(dict(scenario=n,group=k,rows=len(t),kg=kg,x=x,y=y,z=z,kgm=kg*(z-300)*.001))
    m=[t for rows in p.values() for t in rows]
    candidates=[r for r in posed if r['estimate']==a]
    # Include the 500 g level task separately. Resolve its angles from paired local coordinates.
    local=next(r for r in read('pose')if r['task']=='level'and r['obj']=='0.5'and r['upper']=='315')
    a0=float(local['shoulder']);a1=a0+float(local['relative_E'])
    ph=lambda d:cmath.exp(1j*math.radians(d))
    S=complex(-12.6,930)
    E=S+315*ph(a0);W=E+305*ph(a1)
    c=[]
    for r in read('arm_mass'):
        if r['elbow']!='80'or r['estimate']!=a or r['link']=='-1':continue
        j=int(r['link']);kg=float(r['mass_kg']);u=complex(float(r['local_x']),float(r['local_z']))
        if r['id']=='elbow_cowl':kg=max(kg,.065777)
        if r['id']=='forearm_skin':kg=max(kg,.0962);u=169
        c.append((kg,[S,E,W][j]+u*ph([a0,a1,0][j])))
    inc=movable-sum(u for u,v in c)
    assert inc>0
    c.append((inc,W+100))
    cc=sum(u*v for u,v in c)/movable
    candidates.append(dict(name='level500',point_x_mm=cc.real,point_z_mm=cc.imag))
    for q in candidates:
        k=q['name'];x,z=float(q['point_x_mm']),float(q['point_z_mm'])
        load=0;X=Z=0
        if k.startswith('tray'):
            load=.50;X,Z=[(265,516),(265,551),(265,601),(325,660),(385,730),(420,790),(475,836)][int(k[4:])]
        elif k=='level500':load=.50;X,Z=781,930
        elif k.startswith('dock'):load=.085;X,Z=470,780
        full=m+[(movable,x,-265,z),(load,X,-265,Z)]
        gross,x,y,z=vec(full)
        J=gross*(z-300)/1000
        results.append(dict(masses=n,layout=layout,deck=deck,N10=secondary,heat=variant,pose=k,object_kg=load,
           kg=gross,x=x,y=y,z=z,payload_margin=110-gross,excess_kgm=J,required_max_base_z=103-J*1000/60,
           mass_z_only=int(z<=300 and gross<=110),gravity_Mxy_Nm=gross*math.hypot(x,y)*.00980665))
for args in product(('low','mid','high'),('panel','legacy','brick'),('low','elevated'),[0,1],['working','extra_plate']):compute(*args)
write('modules',module);write('positions',results)
for key in sorted(set((r['masses'],r['layout'],r['deck'],r['N10'],r['heat'])for r in results)):
    group=[r for r in results if tuple(list(r.values())[:5])==key]
    w=max(group,key=lambda r:r['z'])
    shift.append(dict(masses=key[0],layout=key[1],deck=key[2],N10=key[3],heat=key[4],max_z_pose=w['pose'],max_z=w['z'],
        min_z=min(r['z']for r in group),max_mass=max(r['kg']for r in group),max_overturn_Nm=max(r['gravity_Mxy_Nm']for r in group),
        kgm_excess=w['excess_kgm'],need_remove_at940=max(0,w['excess_kgm']/.64),rows=len(group),mass_z_pass=sum(r['mass_z_only'] for r in group)))
write('growth',shift)

# Final S44 23-out/27-in alternate is separate from EE45 stops. Reconcile at mid, same hypothetical plane.
cw=read('N40-crosswalk')
assert len(cw)==50 and sum(q['action']=='remove'for q in cw)==23
delta=[(float(q['kg'])*(1 if q['action']=='add'else -1),*[float(q[v]) for v in 'xyz'])for q in cw]
before=next(r for r in read('load44')if r['scenario']=='mid'and r['growth']=='1' and r['reference']=='Hermes_arithmetic'and r['pose']=='extended_half')
check=next(r for r in read('L22-transfer')if r['pack']=='N40'and r['pose']=='extended_half'and r['added_head_kg']=='0.5')
def back(q):return (-q[0],*q[1:])
reference=vec([(float(before['kg']),*[float(before[t+'_mm'])for t in 'xyz'])]+[back(take(x))for x in s if x['module']=='L21']+delta+L+[(.50,0,0,940)])
assert abs(float(check['kg'])-reference[0])<.0001 and abs(float(check['z'])-reference[3])<.001,(reference,check)
change=[back(t)for t in current]+[take(r)for r in s if reason(r)=='replace with EE45']+delta
alt=[]
for r in results:
    if r['layout']!='panel'or r['N10']or r['heat']!='working'or r['masses']!='mid':continue
    dz=127.5 if r['deck']=='elevated'else 0
    total=vec([(r['kg'],r['x'],r['y'],r['z'])]+[(w,x,y,z+dz)for w,x,y,z in change]+[(-.5,0,0,920),(.5,0,0,940)])
    alt.append(dict(sleeve='S44 alt only',deck=r['deck'],pose=r['pose'],raw_S44_extended_kg=reference[0],raw_S44_extended_z=reference[3],
            amended_kg=total[0],amended_z=total[3],growth_kg=total[0]-reference[0],difference_to_EE45=total[0]-r['kg'],above300_kgm=total[0]*(total[3]-300)/1000))
write('S44-comparison',alt)

# G44 custom comparison with separate drive island. Carry the whole bay as an allowance.
native=[]
for u in read('integrated_mass'):
    if (u['model'],u['level'],u['pack'],u['berth'],u['load'])!=('4WD','mid','N40','fixed_centre','task'):continue
    p=next(r for r in results if r['masses']=='mid'and r['layout']=='panel'and r['deck']=='low'and r['N10']==0 and r['heat']=='working'and r['pose']==u['pose'])
    W,B=float(u['wheel']),float(u['bay'])
    seg=[(p['kg'],p['x'],p['y'],p['z']),(-60,0,0,103),(4*W,-8,0,67.5),(B,0,0,205),(5.3,26,0,85.5)]
    if p['pose']=='park':seg.append((.50,-12.6,-265,930))
    if p['pose'].startswith('dock')or p['pose']=='tray6':
        seg.append((p['object_kg'],0,2,0))
        seg.append((-p['object_kg'],0,0,0))
    now,x,y,z=vec(seg)
    gt=float(u['mass'])
    native.append(dict(pose=p['pose'],wheel_kg=W,bay_kg=B,drive_floor_kg=5.3,G44_kg=gt,G44_Z=u['Z'],
        EE45_kg=now,delta_to_G44=now-gt,x=x,y=y,z=z,bay_max_at110=B+110-now,spare_over_bay=110-now,
        retained_upper_control_kg=1.3,unknown_propulsion_Wh='TBD',nominal_allwheel_W=4*700,N40_cont_A_at48=40,
        N40_residual_at_rated_W=48*40-4*700,qualified=0))
assert len(native)==45
write('G44-handoff',native)
