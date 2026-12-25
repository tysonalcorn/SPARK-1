"""Stationary G36 shoe, incremental 3-D elasticity and section check. N,mm."""
from pathlib import Path
from functools import lru_cache
from itertools import product
import sys, csv, io, hashlib, zipfile
import math
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

if not __debug__:
    raise ValueError("Assertions required")
src,out=map(Path,sys.argv[1:3])
cap="cap" in sys.argv[3:]
if cap:out=out/"g37"
out.mkdir(parents=True,exist_ok=True)
E=69000.0
nu=.33
G=E/(2*(1+nu))
g=9.80665
loads=(3*g*7.1,1000.)
bores=[(157,283,6,7),(281,277,4,10)]
def write(filename,rows):
    with (out/(filename+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k:round(float(v),10) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
archive=src/"results/station.zip"
assert digest(archive)=="9687a0fd7013e5dfc8810e7debcb95ece929941226e51b1bd293c5a248bbbb35"
assert digest(src/"station.py")=="647c4f601c4c3017f250b9adab464049f19a92eab1e0dac7f2ad60803375b4c3"
# Eight-node, fully integrated trilinear elasticity.
xyz=np.array(list(product([0,1],repeat=3)))
sign=2*xyz-1
@lru_cache(None)
def brick(dx,dy,dz):
    d=np.array([dx,dy,dz])
    K=np.zeros((24,24))
    C=np.eye(6)*G
    C[:3,:3]=np.eye(3)*2*G+E*nu/((1+nu)*(1-2*nu))
    for pt in sign/np.sqrt(3):
        weights=1+sign*pt
        dx1,dy1,dz1=(sign*weights.prod(axis=1)[:,None]/weights/(4*d)).T
        B=np.zeros((6,24))
        B[0,0::3]=dx1
        B[1,1::3]=dy1
        B[2,2::3]=dz1
        B[3,1::3],B[3,2::3]=dz1,dy1
        B[4,2::3],B[4,0::3]=dx1,dz1
        B[5,0::3],B[5,1::3]=dy1,dx1
        K+=B.T@C@B*d.prod()/8
    return K

# Rigid modes and a constant, traction-free uniaxial strain patch.
d0=np.array([3,2,4])
k0=brick(*d0)
assert np.sum(abs(np.linalg.eigvalsh(k0))<1.e-6)==6
u0=(xyz*d0*[1,-nu,-nu]).ravel()
assert abs(u0@k0@u0/(E*d0.prod())-1)<1.e-10

def axis(turns,h):
    return np.r_[np.concatenate([np.linspace(a,b,math.ceil((b-a)/h),endpoint=False)
        for a,b in zip(turns,turns[1:])]),turns[-1]]

def mesh(h,mode,foot=False,matched=False):
    X=axis([82,140,151,157,163,218,277,281,285,313],h)
    Y=axis([70,80,84,90,96,103,106],h)
    Z=axis([229,248.5,273,277,281,283,289,338,344],h)
    if foot or matched:
        X=axis([82,140,151,157,163,218,277,281,285,313,332.5,341.5,538.5,547.5,550,555,558,571,574],h)
        Y=axis([67,70,80,84,88,90,96,97,103,106,114.5,123.5,133],h)
        Z=axis([229,242,248.5,253,273,277,281,283,286,289,315,338,344],h)
    if cap:Z=np.r_[axis([210,229],h)[:-1],Z]
    grid=np.array(np.meshgrid(X,Y,Z,indexing="ij")).reshape(3,-1).T
    a=np.array(np.meshgrid(*[np.arange(len(v)-1) for v in [X,Y,Z]],indexing='ij')).reshape(3,-1).T
    elem=np.ravel_multi_index((a[:,None,:]+xyz[None,:,:]).transpose(2,0,1),(len(X),len(Y),len(Z)))
    lower=grid[elem[:,0]]
    upper=grid[elem[:,-1]]
    x,y,z=((lower+upper)*.5).T
    inside=((z<248.5)&(y>80)&(y<103)) | ((x>140)&(y>96)&(y<103)) | ((x>140)&(z>338)&(y<103)) | ((x>218)&(y>103))
    if foot or matched:
        inside=((z<248.5)&(y>80)&(y<103)) | ((x>140)&(y>96)&(y<103)) | ((x>140)&(z>338)&(y>70)&(y<103)) | ((x>218)&(y>103)&(y<106))
        inside|=(x>313)&(y>103)&(z<253)
        inside|=(x>555)&(x<571)&(y<97)&(z>242)&(z<315)
        inside|=(x>550)&(x<558)&(y<80)&(z>286)&(z<315)
        for xc in (337,543):
            inside&=(x-xc)**2+(y-119)**2>=4.5**2
    for u,v,r,_ in bores:
        if mode=="intact":continue
        dx,dz=abs(x-u),abs(z-v)
        if mode=="enlarged":
            dx=np.maximum(0,dx-(upper[:,0]-lower[:,0])/2)
            dz=np.maximum(0,dz-(upper[:,2]-lower[:,2])/2)
        inside&=(dx**2+dz**2>=r*r-1e-8)|(y<96)|(y>106)
    if cap:
        inside &= z>229
        inside |= (z<229)&(x<313)&(y>80)&(y<103)
    if matched:
        inside&=x<313
    nodes,idx=np.unique(elem[inside].ravel(),return_inverse=True)
    return grid[nodes],idx.reshape(-1,8),(upper-lower)[inside]

def solve(h,mode,foot=False,matched=False):
    v,e,d=mesh(h,mode,foot,matched)
    dims,groups=np.unique(d.round(9),axis=0,return_inverse=True)
    dof=(e[:,:,None]*3+np.arange(3)).reshape(-1,24).astype(np.int32)
    ke=np.array([brick(*k)for k in dims])
    I=np.repeat(dof,24,axis=1).ravel()
    J=np.tile(dof,(1,24)).ravel()
    K=coo_matrix((ke[groups].ravel(),(I,J)),shape=(3*len(v),3*len(v))).tocsc()
    del I,J
    mobile=~((v[:,0]>=313)&(v[:,1]>=88)&(v[:,2]==229)) if foot else ((v[:,0]<313-1e-6)|(v[:,2]<229))
    free=np.repeat(mobile,3)
    area=d.prod(axis=1)
    F=np.zeros((len(v),3,3))
    F[:,2,2]=-np.bincount(e.ravel(),np.repeat(area*2.7e-6*g/8,8))
    # Matched unit-width-normalized line loads across two 6 mm pads.
    for i,yref in enumerate([87,93]):
        ids=np.flatnonzero((v[:,0]==82)&(v[:,2]==248.5)&(abs(v[:,1]-yref)<3.00001))
        ids=ids[np.argsort(v[ids,1])]
        lengths=np.diff(v[ids,1])
        F[ids,2,i]=-(np.r_[0,lengths]+np.r_[lengths,0])/12
        assert abs(F[:,2,i].sum()+1)<1.e-10 and abs(v[:,1]@F[:,2,i]+yref)<1.e-9
    f=F.reshape(-1,3)
    U=np.zeros_like(f)
    solver=splu(K[free,:][:,free],permc_spec="MMD_AT_PLUS_A",diag_pivot_thresh=0.0,
                options={"SymmetricMode":True})
    U[free]=solver.solve(f[free])
    R=K@U-f
    assert np.max(abs(R[free]))<1e-7
    for i in range(3):
        r=R[:,i].reshape(-1,3)
        r[mobile]=0.
        check=r+F[:,:,i]
        assert abs(check.sum(axis=0)).max()<1.e-6
        assert abs(np.cross(v-[313,119,229],check).sum(axis=0)).max()<1.e-4
    A=f.T@U
    assert np.max(abs(A-A.T)) < 1e-9
    a=A[0,0]
    b=(A[1,0]-a)/6
    t=(A[1,1]-A[0,1]-A[1,0]+a)/36
    c=a-b*b/t
    assert c>0 and t>0
    print(h,mode,len(v),len(e),area.sum(),a*loads[0],a*1000,87-b/t,A[0,2],flush=True)
    return dict(h_mm=h,bore=mode,nodes=len(v),bricks=len(e),volume_mm3=area.sum(),
           tip_mm_N=a,elastic_axis_y_mm=87-b/t,min_mm_N=c,roll_coupled_mm_N=a-c,
           slope_rad_N=b,rot_rad_Nmm=t,dead_mm=A[0,2],overhang_N=-F[:,2,2].sum(),
           F3g_mm=a*loads[0],F1000_mm=a*1000,release=0)

if "matched" in sys.argv[3:]:
    write("matched",[solve(h,"center",False,True)for h in (6.,4.5)])
    sys.exit(0)
if "sole" in sys.argv[3:]:
    rows=[]
    for h in (6.,4.5):
        rows.append(solve(h,"center",True))
        write("sole",rows)
    sys.exit(0)
models=[]
for h,mode in [(5,"center"),(3.5,"center"),(3.5,"intact"),(3.5,"enlarged"),(2.5,"center"),(2.5,"enlarged")]:
    models.append(solve(h,mode))
    write("elasticity",models)

