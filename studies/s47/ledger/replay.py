# SPDX-License-Identifier: MIT
"""Parked occurrence reconciliation and support study. Research only."""
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
from itertools import product,combinations
import math as m, csv
from cmath import rect
D=Path(__file__).resolve().parent
g=9.80665
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def load(stem):return read(D/'input'/(stem+'.csv'))
for r in read(D/'inputs.csv'):
    if r['extract']:assert sha256((D/'input'/r['extract']).read_bytes()).hexdigest()==r['sha256'],r
def write(name,a):
    with (D/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,list(a[0])+['release'],lineterminator='\n');w.writeheader()
        for r in a:w.writerow({k:round(v,10) if isinstance(v,float) else v for k,v in r.items()}|{'release':0})
def index(items,key='id'):
    d={r[key]:r for r in items}
    assert len(d)==len(items)
    return d
def vector(r):
    kg=float(r['kg'])
    return (kg,*(kg*float(r[c] or 0)for c in 'xyz'))
def pos(kg,x,y,z):return kg,x*kg,y*kg,z*kg
def total(v):return tuple(map(m.fsum,zip(*v,strict=True)))
def negative(v):return tuple(-x for x in v)
def diff(a,b):return total([a,negative(b)])
def values(v):
    kg,x,y,z=v
    return dict(kg=kg,x=x/kg if kg else '',y=y/kg if kg else '',z=z/kg if kg else '')
def centers(v):
    kg,x,y,z=v
    return dict(**values(v),kg_mm_X=x,kg_mm_Y=y,kg_mm_Z=z,weight_N=kg*g,Mx_Nm=-y*g/1000,My_Nm=x*g/1000)
def sumrows(values):return total(map(vector,values))
def normal(r):return {k:float(r[k]) if r[k]!='' else '' for k in ['kg','x','y','z']}
cad=index(load('G47-readback'))
assert len(cad)==2138 and list(cad)==list(index(load('G47-parked')))
book={};log=[];bridge=[];mismatch=[]
def put(k,r,src,group,basis,account='installed'):
    assert k not in book,k
    base=dict(id=k,account=account,module=group,basis=basis,from_file=src,**normal(r))
    book[k]=base
    log.append(dict(stage=src,change='add',**base))
def remove(k,src,reported=None):
    item=book.pop(k);a=vector(item)
    if reported:
        b=vector(reported)
        if b[0]<0:b=negative(b)
        if abs(a[0]-b[0])>1e-7 or max(map(abs,diff(a,b)[1:]))>.0001:
            mismatch.append(dict(stage=src,id=k,actual_kg=a[0],subtracted_kg=b[0],**dict(zip(('net_correction_kg','X_kgmm','Y_kgmm','Z_kgmm'),diff(b,a)))))
    log.append(dict(stage=src,change='retire',**(item|dict(kg=-a[0]))))
def checkpoint(stage):
    v=sumrows(book.values())
    bridge.append(dict(stage=stage,entries=len(book),**centers(v)))
    return v
old=index(load('S46-joined-ids'),'cad_id')
for k,r in old.items():put(k,r,'S46-joined-ids',r['module'],r['basis'])
for r in load('S46-parked'):
    if r['cad_id'] or r['basis']=='edit':continue
    put(r['id'],r,'S46-parked',r['module'],r['basis'],'external' if r['basis']=='load'else 'reserve')
base=checkpoint('S46 full with shoulder challenge')
for r in load('EE47-retired'):
    k=r['cad_id'] or r['id']
    if k=='K24_SL09_hub':continue
    remove(k,'EE47-retired',r)
dims=index([r for r in load('EE47-dims') if r['case']=='A'],'key')
for r in load('EE47-mass'):
    k=r['key']
    if r['case']!='A' or k.startswith(('origin_','finish_','retired_')):continue
    if k in dims:put(k,r,'EE47-mass','EE47 '+dims[k]['group'],dims[k]['basis'])
    else:
        assert k in ('drive_fuses_STO_dump_precharge','drive_looms','wheel_restraints','hardware')
        put(k,r,'EE47-mass','electrical and restraint','planning allowance','reserve')
put('upper GX11 pair',dict(kg=.92,x=0,y=0,z=420),'EE47-contactors','electrical and restraint','2 x 460 g at provisional location','reserve')
hub=vector(book['K24_SL09_hub'])
a=checkpoint('EE47A four contactors with retained hub')
ref=vector(next(r for r in load('EE47-contactors') if r['case']=='A' and r['GX11_beyond_D_allowance']=='2'))
assert max(map(abs,diff(diff(a,hub),ref)))<.001
for src,group in [('G46-mass90','Shoulder 90'),('G47-beam_mass','Pod and mounts'),('G47-pull_delta','Pull'),('G47-shell_delta','Pod skin'),('G47-guard_delta','Front enclosure')]:
    if src=='G47-beam_mass':
        for k,r in dims.items():
            if r['group'].endswith('cover'):remove(k,'EE47-dims')
        checkpoint('Flat covers removed')
    for r in sorted(load(src),key=lambda t:float(t['kg'])):
        k=r['id'] if r['id']!='previous' else 'service_plinth'
        if float(r['kg'])<0:remove(k,src,r);continue
        material=r.get('material') or r.get('density')
        if src=='G46-mass90':
            material='catalog comparison' if k=='G46_HJ2_90' else ('alu' if k in ('G46_cup','G46_face','G46_channel')else 'steel')
        if src=='G47-pull_delta':material='alu'
        if src=='G47-guard_delta':material='skin' if k=='shield' else 'steel' if k.startswith(('front','toe')) else 'alu'
        put(k,r,src,group,material)
    full=checkpoint(src)
assert len(book)==2174 and set(cad)=={k for k,r in book.items() if r['account']=='installed'}
replay=vector(load('G47-mass')[0])
corr=total(tuple(r[k]for k in ('net_correction_kg','X_kgmm','Y_kgmm','Z_kgmm')) for r in mismatch)
assert max(map(abs,diff(diff(full,corr),replay)))<.001
write('signed',log);write('bridge',bridge);write('corrections',mismatch)
rows=[];material=[]
for k,r in cad.items():
    p=book[k]
    rows.append(dict(pos=r['pos'],**p))
    mat=p['basis']
    expected={'steel':7.85,'alu':2.7,'skin':1.27,'Al':2.7,'1.27':1.27,'2.7':2.7,'7.85':7.85}.get(mat)
    if expected and p['from_file'].startswith(('EE47','G47','G46')):
        offset=float(r['mm3'])*expected*1e-6-p['kg']
        residual=m.dist([float(r[j])for j in 'xyz'],[float(p[j])for j in 'xyz'])
        assert abs(offset)<1e-7 and residual<.00002,(k,offset,residual)
        material.append(dict(id=k,rho_g_cm3=expected,kg=p['kg'],vol_error_kg=offset,centroid_diff_mm=residual))
write('material',material);write('occurrences',rows)
write('reserves',[r for k,r in book.items() if k not in cad])
for f,keys in [('modules',('account','module')),('basis',('account','basis')),('classes',('account',))]:
    agg=defaultdict(list)
    for r in book.values():agg[tuple(r[k] for k in keys)].append(r)
    write(f,[dict(**dict(zip(keys,k)),terms=len(v),**centers(sumrows(v)))for k,v in sorted(agg.items())])
print('corrected',centers(full),'vs source',values(replay),'reconciled',len(cad),'material',len(material))

# Wing reaction limits for the keyed catch. X pitch 11, Y331.5, Z contact on 3 mm tray edge.
carts={};pods={};root=[];stops=[];summ=[]
for p,sy in [('D',1),('U',-1)]:
    sel=[r for r in load('G47-cart_mass')if r['id'].startswith(p)]
    assert len(sel)==32
    carts[p]=sumrows(book[r['id']]for r in sel)
    assert max(map(abs,diff(carts[p],sumrows(sel))))<1e-5
    parts=[r for k,r in book.items() if r['account']=='installed' and
          r['from_file'] in ('EE47-mass','G47-beam_mass','G47-pull_delta','G47-shell_delta')
          and r['module']!='EE47 drive' and k not in ('L_rail','R_rail','support-62','support62') and not k.startswith('T8_') and sy*r['y']>0]
    pods[p]=sumrows(parts)
    for name,v,c in [('pod',pods[p],len(parts)),('drawer',carts[p],len(sel))]:summ.append(dict(side=p,scope=name,n=c,**centers(v)))
    a=values(carts[p]);b=values(pods[p])
    F=5*g*a['kg']
    for x in [-47,47]:
        yaw=F*(a['x']-x)
        transfer=F*(a['z']-212.5)
        # Full yaw at one dog is an imposed bounding couple. Other bound routes it to the guide.
        for path in ['guide takes yaw','one pin only with guide','dog takes yaw']:
            n=F/2+abs(yaw)/11 if path=='dog takes yaw' else F if 'one pin' in path else F/2
            bore=4;Dpin=8
            section=m.pi*(Dpin**4-bore**4)/(32*Dpin)
            area=m.pi*(Dpin**2-bore**2)/4
            for z in (208,205.5,203):
                # Cut at pocket mouth to end bearing plane. 3 mm bed clearance is not a bearing surface.
                stops.append(dict(side=p,wing_x=x,path=path,outward_N=F,pitch_to_guide_Nm=transfer/1e3,
                    incident_yaw_Nm=yaw/1e3,peak_pin_N=n,bearing_plane_z=z,mean_shear_MPa=n/area,
                    dog_bore_projection_MPa=n/(5*8),local_bend_MPa=n*(212.5-z)/section,
                    ligament_shear_MPa=n/(2*4.38*5),tray_line_MPa=F/(19*3),slotted_edge_mm=2.03,head_seat_radial_mm=1.15))
        for vertical,impact,bolts,pry in product([1,4.5],[False,True],[1,2],[1,1.5]):
            f=F if impact else 0
            v=b['kg']*g*vertical
            roll=v*(abs(b['y'])-128)+f*(a['z']-151)
            yaw_m=abs(f*(a['x']-x))
            twist=v*abs(b['x']-x)
            lever=30 if bolts==2 else 6
            direct=roll/(20*bolts)
            yterm=yaw_m/lever
            shear=v/bolts+twist/lever
            axial=5000+pry*(direct+yterm)
            eq=m.hypot(axial,m.sqrt(3)*shear)
            root.append(dict(side=p,wing_x=x,vertical_g=vertical,outward_g=5*int(impact),M6_live=bolts,prying=pry,vertical_N=v,
                toe_roll_Nm=roll*.001,axle_twist_Nm=twist*.001,yaw_Nm=yaw_m*.001,lever_sensitivity_mm=lever,
                axial_N=axial,shear_N=shear,eq_N=eq,headroom_8p8_N=11600-eq,headroom_12p9_N=19500-eq,
                equilibrium_verified=0))
write('pod-summary',summ);write('dog',stops);write('wing',root)
print('Largest pin load',max(r['peak_pin_N'] for r in stops))
for n,h in product([1,2],[1,4.5]):
    f=max((r for r in root if r['M6_live']==n and r['vertical_g']==h),key=lambda r:r['eq_N'])
    print('M6',n,h,f)

# Independent M6 sensitivity. Take most favorable compressive line within an inset sole.
# Use max, not sum, of simultaneous lower requirements on the one tensile bolt.
toe=[]
for p,x,inset,vertical,sign in product('DU',[-47,47],[0,0.25,1,2],[1,4.5],[-1,1]):
    a=values(carts[p]);b=values(pods[p])
    v=b['kg']*vertical*g;F=a['kg']*5*g
    edge=21-inset
    # X local positive towards surviving screw. No friction, X/Z shear only by pilot + remaining bolt.
    local=sign*(a['x']-x)
    roll=(v*(abs(b['y'])-128)+F*(a['z']-151-inset))/(20-inset)
    yaw=max(F,F*(edge-local)/(edge-15),F*(edge+local)/(edge+15))
    tension=max(roll,yaw)
    shear=v*abs(b['x']-x)/m.hypot(15,11)
    eq=m.hypot(5000+1.5*tension,m.sqrt(3)*shear)
    toe.append(dict(side=p,wing_x=x,bolt_x=x+15*sign,edge_inset_mm=inset,vertical_g=vertical,vertical_N=v,outward_N=F,
         pitch_required_N=roll,yaw_required_N=yaw,min_bolt_shear_N=shear,external_tension_N=tension,eq_N=eq,
         margin8p8_N=11600-eq,margin12p9_N=19500-eq))
write('toe',toe)
# Pose sensitivities use the S46 wrist transformations and substitute rotating channel and shoulder output.
s=complex(-12.6,930)
def motion_delta(name):
    if name=='park':return (0,0,0,0)
    w={'pull_down0.0':457+1016j,'button1371.6':259+1359.6j,'tray6':475+1017j,'dock1012':432+984j}[name]-s
    beta=m.acos((abs(w)**2-315**2-305**2)/(2*315*305))
    theta=m.atan2(w.imag,w.real)-m.atan2(305*m.sin(beta),315+305*m.cos(beta))
    parts=[]
    for src,d,k1,k2 in [(book,1,'G46_channel','G46_output'),(old,-1,'G28_U_channel','G28_S_out')]:
        for k,r in src.items():
            if k!=k1 and not k.startswith(k2):continue
            z=(complex(float(r['x']),float(r['z']))-s)*(rect(1,theta+m.radians(115))-1)
            parts.append((0,d*z.real*float(r['kg']),0,d*z.imag*float(r['kg'])))
    return total(parts)
refposes={r['pose']:vector(r) for r in load('S46-joined-summary') if r['upper']=='mid' and r['load']=='task'}
poses={k:total([full,diff(v,refposes['park']),motion_delta(k)]) for k,v in refposes.items()}
empty=diff(full,vector(book['object']))
poses.update(empty=empty,hub_in_catalog=diff(full,hub),tray_250g=diff(poses['tray6'],pos(.25,475,-263,836)))
for p,sign in [('D',1),('U',-1)]:
    poses[p+'_withdrawn_240']=total([empty,(0,0,sign*240*carts[p][0],0)])
    poses[p+'_off']=diff(empty,carts[p])
for station in [3,7]:poses[f'wheel_assumption_{station}kg']=total([full,pos(4*(station-5),-13,0,67.5)])
points=dict(RR=(-202,-236),RL=(-202,236),FR=(176,-236),FL=(176,236))
def yz(v):return (v[1]/v[0],v[2]/v[0],v[3]/v[0])
def vertices(contacts,x,y,weight):
    # System has three scalar equilibrium constraints. Vertices have at most three positive loads.
    for i,j,k in combinations(contacts,3):
        a,b=contacts[i];c,d=contacts[j];e,f=contacts[k]
        det=(a-e)*(d-f)-(c-e)*(b-f)
        if abs(det)<1e-9:continue
        u=((x-e)*(d-f)-(c-e)*(y-f))/det
        v=((a-e)*(y-f)-(x-e)*(b-f))/det
        w=1-u-v
        if min(u,v,w)<-1e-9:continue
        q={i:weight*u,j:weight*v,k:weight*w}
        assert abs(sum(q[t]*contacts[t][0] for t in q)-weight*x)<1e-6
        assert abs(sum(q[t]*contacts[t][1] for t in q)-weight*y)<1e-6
        yield q
conditions=[];support=[];lip=[]
for name,v in poses.items():
    kg=v[0];weight=kg*g
    x,y,z=yz(v)
    front=(x+202)/378;right=(236-y)/472
    ma=min(front,right)
    lo=max(0,front+right-1)
    miss=2*lo/m.hypot(1/189,1/236)
    conditions.append(dict(pose=name,**centers(v),gap110_kg=110-kg,front_N=front*weight,right_N=right*weight,FRmin_N=lo*weight,FRmax_N=ma*weight,FRloss_mm=miss))
    for name2,f in [('bilinear',front*right),('rigid upper',ma)]:
        for h,d,share in product([3,6.35],[.055,.070],[.25,1.]):
            R=.0675;lever=m.sqrt(h*(135-h))/1000
            T=1.5*weight*(lever*f+R*d*share)
            lip.append(dict(pose=name,model=name2,normal_N=f*weight,step_mm=h,drag=d,drag_at_wheel=share,
                Nm=T,margin23p6_Nm=23.6-T,mu_equiv_unfactored=T/(1.5*R*f*weight),mu_equiv_factored=T/(R*f*weight)))
    presses=[0,22.2] if name=='pull_down0.0' else [0]
    for lost,acc,press in product(['none',*points],[0,.07],presses):
        # +X effective inertia plus grade, offset opposing handle force. No lateral forces credited.
        qx=x+acc*z+press*1219/weight
        Q=acc*weight+press
        need_R=(acc*weight*(236-y)+press*(236+263))/472
        need_L=Q-need_R
        live={k:p for k,p in points.items() if k!=lost}
        modes=['primary']
        if lost!='none':modes.append('roller at plane')
        for mode in modes:
            if mode!='primary':live['backup']=(25.2,m.copysign(224.2,points[lost][1]))
            feas=list(vertices(live,qx,y,weight))
            for j,q in enumerate(feas or [{}],1):
                row=dict(pose=name,lost=lost,mode=mode,load_g=acc,pull_N=press,projection_x=qx,vertex=j,feasible=int(bool(q)),
                    **{k+'_N':q.get(k,0) if q else '' for k in [*points,'backup']},need_R_N=need_R,need_L_N=need_L)
                for mu in [.35,.60]:
                    cap=[sum(min(mu*q.get(k,0),23.6/.0675)for k in points if k[1]==side)for side in 'RL']
                    row[f'side_margin_{int(mu*100)}_N']=min(cap[0]-need_R,cap[1]-need_L)if q else ''
                support.append(row)
write('poses',conditions);write('support',support);write('lip',lip)
for r in support:
    if r['pose']=='park' and r['load_g']==.07 and r['lost']=='FR':print(r)
print('park',conditions[0])
for r in lip:
    if r['pose']=='park' and r['step_mm']==6.35 and r['drag']==.055:print(r)
prices=[]
for tag,k in [('G46-delta','G46-15'),('G46-delta','G46-04'),('EE47-delta','P1'),('EE47-delta','R1'),('EE47-delta','R2'),('EE47-delta','R3'),('EE47-delta','R4'),('EE47-delta','D1'),('EE47-delta','D2'),('EE47-delta','D3'),('EE47-delta','D4'),('EE47-delta','D5'),('EE47-delta','D6')]:
    r=index(load(tag))[k]
    status='new reference' if k in ['G46-15','P1','R1'] else 'carried' if k in ['G46-04','R2','R3','R4'] else 'open'
    prices.append(dict(study=tag,id=k,part=r['part'],qty=r.get('A_qty',r.get('qty')),comparison=status,
        USD_extended=r.get('A_ext_USD',r.get('extended')),reference=r.get('reference',r.get('source')),canonical='excluded'))
write('comparisons',prices)

