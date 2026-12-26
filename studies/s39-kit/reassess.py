"""Additional checks on the unmodified S39 BREP. Neither a load rating nor a machine instruction."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'s39'))
from core import *
import math
src=Path('../s39/results')
assert h(src/'Fixture39.zip')=='d209aa0540fd6ffa52e4fbb190ea6e7e078b9083a08b755c0f418f4128bf8deb'
p=readin(src/'parts.csv',src/'Fixture39.zip')
assert len(p)==331
tol=[]
def check(case,a,b,v,e,required):
    mm=sum(i.Volume() for i in v.intersect(p[b]).Solids())
    assert (mm>1.e-6)==required,(case,a,b,mm)
    tol.append(dict(challenge=case,part=a,receiver=b,parameter_mm=e,overlap_mm3=round(mm,7),interference=int(mm>1.e-6),release=0))
for k,s in p.items():
    if not k.startswith('spacer_M5'):continue
    i,j=np.sign(bb(s)[:2]).astype(int)
    for dx in [-.15,-.12,.12,.15]:
        check('fastener X offset',k,f'post{i}_{j}',s.translate((dx,0,0)),dx,abs(dx)>.13)
for i in [-1,1]:
    y=i*63
    # Diameter at the mouth of a 90 degree seat fixes the top plane.
    for d in [8,8.8,8.96]:
        z=425.10-(d-8)/2+.30
        for x in [18.6,28.4]:
            q=cone(x,y,z,427.4,d,4)
            check('no rim M4 OD',f'F39_b_{i}_{x}',f'F39_lug{i}',q,d,d>8.8 and x>25)
    for d in [10,10.8,11.2]:
        for z in [446,510]:
            x=10.9-(d-5)/2
            q=cq.Solid.makeCone(d/2,2.5,10.9-x,(x,y,z),(1,0,0))
            check('no rim M5 OD, full cone',f'face_M5_{y}_{z}','C39_ctrl',q,d,d>10.8)
    for d in [10,10.4,10.48,10.57]:
        # NOT an approved alternative. Keep the 0.30 straight rim, same length and mouth.
        tip=418.90-(d-10)/2
        check('rear OD with rim',f'F39_screw{i}','rib_-1_415',cyl(-62,y,tip,422,5),d,d>10.48)
assert len(tol)==160
save('tolerance',tol)
# A pure axial reaction at each remaining point. A negative reaction demands positive retention.
rows=read(src/'parts.csv')
G=9.80665
def lump(state,plane):
    q=[]
    for r in rows:
        if r['solid_g']=='unknown' or (state=='frame' and r['group'] not in ('base','frame','bracket')):continue
        if plane=='posts' and r['group']=='base':continue
        q.append([float(r['solid_g'])/1000,*p[r['id']].Center().toTuple()])
    if state=='dummy2':q.append([2,-19.5,5,482])
    m=np.sum(q,axis=0)[0]
    return m,np.average(np.array(q)[:,1:],weights=np.array(q)[:,0],axis=0)
rx=[]
for state,plane in product(['frame','torso','dummy2'],['bench','posts']):
    a,b,z=(130,130,175.3) if plane=='bench' else (62,125,208)
    m,c=lump(state,plane)
    W=m*G
    h1=865-z
    free_tip=(150-max(abs(c[0]),abs(c[1])))*W/h1 if plane=='bench' else None
    for n in range(4):
        s=list(product((-a,a),(-b,b)))
        miss=s.pop(n)
        B=np.array([[1,x,y] for x,y in s]).T
        A=np.linalg.inv(B)
        for j,(x,y) in enumerate(s):
            unit=-A[j,1:]/np.linalg.norm(A[j,1:])
            w=np.array([W,W*c[0],W*c[1]])+np.r_[0,100*h1*unit]
            R=A@w
            assert np.linalg.norm(B@R-w)<1e-6
            rx.append(dict(state=state,plane=plane,mass_kg=round(m,6),cg_xyz_mm=txt(c),free_tip_N=round(free_tip,4) if free_tip else 'NA',missing_xy=txt(miss),tested_xy=txt((x,y)),force_xy_N=txt(unit*100),N_at_test=round(R[j],5),required_tension_N=round(max(0,-R[j]),5),all_reactions_N=txt(R),release=0))
    print(state,plane,m,c,free_tip,max(r['required_tension_N'] for r in rx[-12:]))
assert len(rx)==72
save('support',rx)
# Detached comparison only. Additional crown moment challenges independent of stand weight.
load=[]
for plane,a,b,z in [('bench',130,130,175.3),('posts',62,125,208)]:
    F=5.5*4.5*G
    M=F*(1055-z+50)
    for n,sign in product(range(4),[-1,1]):
        s=list(product((-a,a),(-b,b)))
        miss=s.pop(n)
        B=np.array([[1,x,y] for x,y in s]).T
        for i,j in product([-1,1],repeat=2):
            R=np.linalg.solve(B,[sign*F,i*M,j*M])
            load.append(dict(plane=plane,missing=txt(miss),added_vertical_N=round(sign*F,3),moments_Nm=txt((i*M/1000,j*M/1000)),reactions_N=txt(R),max_abs_N=round(max(abs(R)),3),release=0))
    print(plane,M/1000,max(r['max_abs_N'] for r in load[-32:]))
save('head-challenge',load)
print('Volumes by witness',sorted(set((v['challenge'],v['overlap_mm3']) for v in tol)))

