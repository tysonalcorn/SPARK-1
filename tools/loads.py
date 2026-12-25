"""Replay the conditional load screens and compare with published tables.
No CAD package is required. No hardware setup or controller is involved.
"""
import csv, io, itertools, math
from pathlib import Path
import numpy as np

D = Path(__file__).resolve().parent.parent / 'validation'

def read(f):
    with f.open()as stream:return list(csv.DictReader(stream))

def write(key,rows):
    expected=read(D/key)
    assert len(rows)==len(expected), key
    for i, (new,old) in enumerate(zip(rows, expected,strict=True),1):
        assert old.keys()==new.keys()
        for k,v in old.items():
            val='' if new[k] is None else str(new[k])
            if v==val:continue
            try:
                assert math.isclose(float(v),float(val),rel_tol=1e-7,abs_tol=1e-5)
            except (ValueError,AssertionError):
                raise AssertionError((key,i,k,v,val)) from None
    print('Reproduced',len(rows),key)

def axes():
    return {s+str(j)+str(u):(62*a+d,125*b)for s,b in [('L',1),('R',-1)]for j,a in enumerate([-1,1])for u,d in enumerate([0]if b>0 else [-10,10])}
posts={'L0':'post-L0','L1':'T29_post_L','R0':'post-R0','R1':'T29_post_R'}

"""S30. Signed mass, independent stiffness and fastener sensitivity. No torque or release."""

from math import pi,hypot,dist,sqrt,radians
from scipy.integrate import quad
budget=[]
for r in read(D/'prior.csv'):
    dm=sum(float(s['ledger_kg'])*(1.1 if r['tier']=='wide' and s['action']=='install'else 1) for s in read(D/'swap.csv'))
    budget.append(dict(tier=r['tier'],base=r['base'],scope=r['scope'],previous=r['new_kg'],change_kg=round(dm,8),
        total_kg=round(float(r['new_kg'])+dm,8),more_fall_arrest='OPEN',support='external excluded'))
write('budget.csv',budget)
post={k:(62*(1 if k[1]=='1'else -1),125*(1 if k[0]=='L'else -1)) for k in posts}
runs=[]
for family,ref in [('post',post),('screw',axes())]:
    for loss in ['none',*ref]:
        a={k:v for k,v in ref.items() if k!=loss}
        A=np.array([[1.,*v] for v in a.values()]).T
        for weak in (['none',*a] if family=='screw' else ['none']):
            W=np.diag([.25 if k==weak else 1 for k in a])
            inv=W@A.T@np.linalg.inv(A@W@A.T)
            for r in read(D/'supported.csv'):
                m,x,y,z=[float(r[k])for k in ['S30_kg','x_mm','y_mm','z_mm']]
                for gx,gz in [(0,1),(1,1),(3,1),(3,3),(0,-3)]:
                    f=gx*9.81*m;v=gz*9.81*m
                    L=np.array([[v,0.,0.],[x*v,f*(z-147),0.],[y*v,0.,f*(z-147)]])
                    R=inv@L
                    assert abs(A@R-L).max()<1e-6
                    t=np.hypot(R[:,1],R[:,2])-R[:,0]
                    j=t.argmax()
                    # Pair yaw resisted between post groups, never a 20 mm pair alone.
                    V=max(f*(1+hypot(x-u,y-b)/min(dist((u,b),q)for n,q in a.items() if k[:2]!=n[:2]))for k,(u,b)in a.items())
                    runs.append(dict(group=family,tier=r['tier'],out_kg=r['removed_kg'],loss=loss,
                        quarter_stiffness=weak,gxy=gx,gdown=gz,location=list(a)[j],
                        factored_T=round(1.5*max(0,t[j]),3),factored_V=round(1.5*V,3),
                        factored_C=round(1.5*max(R[:,0]+np.hypot(R[:,1],R[:,2])),3)))
write('bounds.csv',runs)
for kind in ['post','screw']:
    sub=[r for r in runs if r['group']==kind]
    print(kind,*[max(r[k]for r in sub)for k in ['factored_T','factored_V','factored_C']])
T=max(9500,max(r['factored_T']for r in runs))
V=max(5900,max(r['factored_V']for r in runs))
print('Local challenge N',T,V)
# Transverse steel barrel at section through vertical tap, use major diameter as void.
steel=[]
for d in [14,15]:
    a=d/2
    I=quad(lambda x:4*(a*a-x*x)**1.5/3,4,a)[0]
    area=quad(lambda x:4*sqrt(a*a-x*x),4,a)[0]
    M=I/sqrt(a*a-16)
    for span in [14.4,19.6]:
        for load in [9300,T,T+2500,T+5000,1.3*T]:
            sigma=load*span/4/M;tau=1.6*load/(2*area)
            vm=hypot(sigma,sqrt(3)*tau)
            steel.append(dict(dia=d,span=span,load_N=load,net_area=round(area,4),Z=round(M,4),bend=round(sigma,4),shear=round(tau,4),
                  proxy_VM=round(vm,3),under_724=vm<=724))
write('barrel.csv',steel)
num=[]
def check(what,v,ref,basis):
    num.append(dict(test=what,value=round(v,4),reference=round(ref,4),ratio=round(v/ref,4),condition=basis))
Y=468.8;SHEAR=Y/sqrt(3)
check('axial proof N',T,35500,'bolt alone')
check('axial plus all shear MPa',hypot(T,sqrt(3)*V)/(pi*6.4**2/4),970,'6.4 root before eccentric bending')
check('washer MPa',T/(pi/4*(15.9**2-9.3**2)),Y,'flat full seating on ring')
check('barrel thread shear MPa',T/(pi*6.6*8*.5),724/sqrt(3),'eight full mm nominal thread proxy')
check('post net MPa',T/(20*(20-15.08)-2),Y,'diametral bore plus corner allowance')
check('post bearing MPa',T/(15*9),Y,'9 effective across both sides')
check('bottom tear MPa',T/(2*3.8*9),SHEAR,'3.8 minimum root wedge proxy')
check('reverse ligament MPa',T/(2*1.46*9),SHEAR,'counterfactual full split toward slot')
check('upright end pressure',T/(20**2-pi*7.8**2-4),Y,'reversal face seated')
check('ring roof shear',T/(pi*15.9*9.4),SHEAR,'punch perimeter only')
A=pi/4*(13.98**2-9.3**2);Z=pi/32*(13.98**4-9.3**4)/13.98
check('hollow pilot combined',hypot(V*6/Z,1.6*V*sqrt(3)/A),Y,'tip force before root concentration')
check('pilot bearing',V/(13.98*4.8),Y,'4.8 effective engagement')
check('outer deck edge',V/(2*2.65*4.8),SHEAR,'ideal two strip path')
check('outer deck short contact',V/(2*2.65*3),SHEAR,'3 effective engagement')
write('limits.csv',num)
fit=[]
for e,b,t in itertools.product([.015,.04,.075],[0,.02,.04],[0,6,12]):
    u=2*e+hypot(72,125)*(radians(b)+t*24e-6)
    fit.append(dict(axis_each_mm=e,yaw_deg=b,differential_K=t,stack_mm=round(u,5),minimum_free_mm=round(.1775-u,5),max_play_mm=round(.2225+u,5)))
write('alignment.csv',fit)
r=max([i for i in steel if i['dia']==15 and i['span']==19.6],key=lambda x:x['load_N'])
allow=724*r['load_N']/r['proxy_VM']
table=[]
for scatter,d,k in itertools.product([.1,.2,.35],[0,20,40],[0,.2,.5]):
    load=T/1.5
    z=12e-6*36.6*210000*d
    lower=((1-k)*load+z)/(.9*(1-scatter))
    upper=(allow/1.5-k*load-z)/(1+scatter)
    table.append(dict(scatter=scatter,deltaK=d,share=k,barrel_limit=round(allow),low_N=round(lower),high_N=round(upper),
        elastic_overlap=lower<=upper))
write('clamp.csv',table)
print('windows',sum(r['elastic_overlap'] for r in table),len(table))

"""S29 independent cross-check and S30 post-face and carrier challenges. SI except mm."""

from math import hypot,pi
records=[]
stock=read(D/'swap.csv')
old=next(r for r in stock if r['id']=='K29_ring')
ring=next(r for r in stock if r['id']=='C30_crossmember')
def vec(m,p):return np.array([m,*[m*x for x in p]])
def rv(r):return vec(abs(float(r['ledger_kg'])),map(float,r['center'].split()))
nodes={k:np.array([62. if k[1]=='1'else -62.,125. if k[0]=='L'else -125.])for k in posts}
for r in read(D/'supported.csv'):
    wide=r['tier']=='wide'
    before=vec(float(r['S29_kg']),map(float,r['S29_xyz_mm'].split()))
    current=vec(float(r['S30_kg']),[float(r[k])for k in ['x_mm','y_mm','z_mm']])
    # Remove only ring below post plane. Preserve earlier 5% on previous deck.
    face=before-(1.05 if wide else 1)*rv(old)
    updated=current-(1.10 if wide else 1)*rv(ring)-(.05 if wide else 0)*rv(old)
    for tag,mass in [('S29',face),('S30',updated)]:
        m,X,Y,Z=mass
        for loss in nodes:
            rest=[k for k in nodes if k!=loss]
            # Shift only one 40 mm compressive survivor, never move a bolt.
            for level in [0,-10,10]:
                for shifted in ([None]if not level else [s for s in rest if s.startswith('R')]):
                    A=np.array([[1,x+(level if shifted==k else 0),y]for k,(x,y)in nodes.items()if k!=loss]).T
                    M=1.5*9.81*3*np.array([[m,0,0],[X,Z-m*208,0],[Y,0,Z-m*208]])
                    R=np.linalg.solve(A,M)
                    for i,k in enumerate(rest):
                        if k==shifted or np.linalg.norm(R[i,1:])<1.e-7:continue
                        normal=-R[i,1:]/np.linalg.norm(R[i,1:])
                        a=R@np.array([1,*normal])
                        if shifted and a[rest.index(shifted)]<0:continue
                        assert np.max(abs(A@a-M@np.array([1,*normal])))<.001
                        records.append(dict(frame=tag,tier=r['tier'],pack_removed_kg=r['removed_kg'],supported_kg=round(m,5),
                           loss=loss,station=k,shift=shifted,dx=level,uplift_N=round(max(0,-a[i]),4)))
write('face.csv',records)
for k in ['S29','S30']:
    p=[max(a['uplift_N']for a in records if a['dx']==dx and a['frame']==k)for dx in [0,-10,10]]
    print(k,'center, negative, positive',p)
    if k=='S29':assert abs(p[0]-8011.656)<.01 and abs(p[1]-8254.392)<.01
rows=[]
for heel in [21,21.5]:
    for F in [5519,1.5*5519]:
        for share in [.5,.25,0.,1.]:
            d=share*27+(1-share)*38-heel
            T=F*(94-heel)/d
            rows.append(dict(heel=heel,F_N=F,X27_fraction=share,total_N=round(T,3),max_M6_N=round(T*max(share,1-share),3),
             vs_10_9_16700_N=round(T*max(share,1-share)/16700,4)))
write('heels.csv',rows)
# Arrival of shank vs pilot. Section gap calculation with fastener stack offset in direction of travel.
gaps=[]
for label,hole,key in [('K29',10.4,.1),('C30',9.2,.2)]:
    for ecc in ([0,.75,1.15]if label=='K29' else[0,.1,.3,.45,.55]):
        room=(hole-8)/2-ecc
        gaps.append(dict(label=label,bolt_offset=ecc,travel_to_contact=round(room,4),
             centered_pilot_travel=key,lead=round(room-key,4)))
write('gaps.csv',gaps)
# Transverse end-bearing spans and bolt-load spread affect the local barrel. Bound directly.
base=next(r for r in read(D/'barrel.csv')if r['dia']=='15')
Z=float(base['Z']);A=float(base['net_area'])
cl=[]
for span,spread,scatter,dt in itertools.product([14.4,19.6],[0,6],[.1,.2,.35],[0,20,40]):
    # Centered uniform loading over spread. Mcenter = P*(2L-b)/8
    gain=hypot((2*span-spread)/8/Z,math.sqrt(3)*1.6/2/A)
    low=(.8*9500/1.5+12.e-6*36.6*210000*dt)/(.9*(1-scatter))
    hi=(724/1.5/gain-.2*9500/1.5-12.e-6*36.6*210000*dt)/(1+scatter)
    cl.append(dict(span=span,spread=spread,scatter=scatter,dT=dt,VM_at_9500=round(gain*9500,2),
      low_N=round(low,2),high_N=round(hi,2),elastic_overlap=low<=hi))
write('distribution.csv',cl)
print('conditional windows',sum(q['elastic_overlap']for q in cl),len(cl))
