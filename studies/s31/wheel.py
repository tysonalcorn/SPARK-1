"""S31 independent static reactions. Inputs N and mm. No machine or device output."""
from shared import *
import itertools
def save(name,rows):
    out('wheel-'+name,[{k:round(v,5) if isinstance(v,(float,np.floating)) else v for k,v in r.items()}for r in rows])
def close(a,b):
    assert np.max(np.abs(np.array(a)-b))<1e-5
M=read(D/'states.csv')
B=read(D/'budget.csv')
boxes={k:txtb(r)for k,r in ref.items()}
a,d,h=94.,138.175,158.
yface=206.
lever=yface-d
z0=70.5
bolt=np.array(list(itertools.product([-37.,37.],[-22.5,22.5])))
ids=['aft_low','aft_high','fore_low','fore_high']
for S,j in [('L',1),('R',-1)]:
    for k,(x,z)in zip(ids,bolt):
        q=boxes[f'G25_{S}_'+k.replace('low','M8_0').replace('high','M8_1')]
        close((q[:3]+q[3:])/2,[x-8,204*j,z+z0])
    q=boxes[f'G25_{S}_tire'];close((q[:3]+q[3:])/2,[-8,236*j,z0])
def mapper(loss):
    mask=np.array([i!=loss for i in ids])
    x,z=bolt[mask].T
    axial=np.array([np.ones(len(x)),x,z])
    shear=np.stack([np.tile([1,0],len(x)),np.tile([0,1],len(x)),np.stack([z,-x],1).ravel()])
    return np.array(ids)[mask],axial,shear,np.linalg.pinv(axial),np.linalg.pinv(shear)
groups={k:mapper(k) for k in ['none']+ids}
Ftable=[];Stable=[];Ptable=[]
def flange(name,F,U):
    # External force and moment on wheel at face center, outboard Y. Bolt forces on wheel = (vx,-T,vz).
    fx,fy,fz=F.T
    mx,my,mz=U.T
    at=np.stack([fy,mz,-mx])
    vt=np.stack([-fx,-fz,-my])
    for loss,(keys,A,C,G,J)in groups.items():
        tension=G @ at;v=J @ vt
        close(A @ tension,at);close(C @ v,vt)
        shear=np.hypot(v[::2],v[1::2])
        eq=np.hypot(np.maximum(tension,0),np.sqrt(3)*shear)
        i,p=np.unravel_index(eq.argmax(),eq.shape)
        if name.startswith('az_'):
            Ptable.append(dict(case=name,lost=loss,peak_axial_N=max(0,tension.max()),peak_shear_N=shear.max(),
                peak_equiv_N=eq[i,p],bolt=keys[i],at_eq_T_N=tension[i,p],at_eq_V_N=shear[i,p],**labels[p]))
        else:
            assert F.shape==(1,3)
            Ftable.append(dict(case=name,lost=loss,fx_N=fx[0],fout_N=fy[0],fz_N=fz[0],Mx_Nm=mx[0]/1e3,
                My_Nm=my[0]/1e3,Mz_Nm=mz[0]/1e3,max_T_N=max(0,tension.max()),max_V_N=shear.max(),
                max_eq_N=eq[i,p],bolt=keys[i],at_eq_signed_T_N=tension[i,p],at_eq_V_N=shear[i,p],
                equiv_MPa=eq[i,p]/36.6,proof_ratio=eq[i,p]/21200))
def station(name,id,F,U):
    Stable.append(dict(case=name,id=id,Fx_N=F[0],Fout_N=F[1],Fz_N=F[2],Mx_Nm=U[0]/1e3,
        My_Nm=U[1]/1e3,Mz_Nm=U[2]/1e3,abs_Mx_plus_abs_Mz_Nm=(abs(U[0])+abs(U[2]))/1e3))
# Vertical comparisons plus applied force sensitivities. Tire-point forces already include axle torque.
mass=max(float(r['total_kg'])for r in B)
tests=[('all_on_one',0,0,mass*9.81),('test_1962N',0,0,1962.)]
for name,N,T,L in [('caseA',450.,10.63,75.),('caseB',650.,26.28,100.)]:
    for i,j in itertools.product([-1,1],repeat=2):
        tests.append((f'{name}_{i}_{j}',i*T*1e3/z0,j*L,N))
for name,fx,fy,N in tests:
    F=np.array([fx,fy,N])
    U=np.cross([0,236-yface,-z0],F)
    flange(name,F[None,:],U[None,:])
    W=np.cross([-8,236-d,-h],F)
    station(name,'root_pair',F,W)
    # Rigid yoke: axial and vertical couples over 188, residual roll must enter by moment.
    fs=[];us=[]
    for sign,key in [(-1,'aft'),(1,'fore')]:
        P=F/2+sign*np.array([0,W[2],-W[1]])/(2*a)
        Q=np.array([W[0]/2,0,0])
        station(name,key,P,Q)
        fs.append(P);us.append(Q+np.cross([sign*a,0,0],P))
    close(sum(fs),F);close(sum(us),W)
# Upper comparison restrained at the direct stations. Counterfactual second cut assumes entire
# sides passed onward to fixed motor faces. A separately supported frame bypasses these faces.
nodes=np.array([[-a,d],[a,d],[-a,-d],[a,-d]])
tags=['L0','L1','R0','R1']
wide=next(r for r in M if r['tier']=='wide'and float(r['removed_kg'])==0)
def state(r):return [float(r[k])for k in ('S31_kg','x_mm','y_mm','z_mm')]
def load(r,xy,down,theta):
    m,x,y,z=state(r)
    k=m*9.81*1.5
    Fx,Fy,W=k*xy*np.cos(np.radians(theta)),k*xy*np.sin(np.radians(theta)),k*down
    return [W,W*x+(z-h)*Fx,W*y+(z-h)*Fy,Fx,Fy,x*Fy-y*Fx]
angle=-np.degrees(np.arctan2(62,125))
cases=[load(wide,3,3,angle)]
labels=[dict(tier='wide',out_kg='0',gxy=3,gdown=3,deg=angle)]
for r in M:
    for xy,down in [(0,1),(1,1),(2,1),(3,1),(3,3),(0,-3)]:
        for theta in (range(-180,180,2) if xy else [0]):
            cases.append(load(r,xy,down,theta))
            labels.append(dict(tier=r['tier'],out_kg=r['removed_kg'],gxy=xy,gdown=down,deg=theta))
cases=np.array(cases)
print('load rows per group',len(cases))
A=np.vstack([np.ones(4),nodes.T])
C=np.stack([np.tile([1,0],4),np.tile([0,1],4),np.stack([-nodes[:,1],nodes[:,0]],1).ravel()])
def split(L,K,load):
    J=K[:,None]*L.T
    R=J @ np.linalg.solve(L @ J,load.T)
    close(L @ R,load.T)
    return R.T
for absent in ['none']+tags:
    K=np.array([i!=absent for i in tags],float)
    down=split(A,K,cases[:,:3])
    shear=split(C,np.repeat(K,2),cases[:,3:]).reshape(-1,4,2)
    for side,j,subs in [('L',1,[0,1]),('R',-1,[2,3])]:
        F=np.zeros((len(cases),3));U=np.zeros_like(F)
        for i in subs:
            if tags[i]==absent:continue
            force=np.column_stack([shear[:,i,0],j*shear[:,i,1],-down[:,i]])
            arm=np.cross([0,-lever,0],force)
            station('restrained_'+absent,tags[i],force[0],arm[0])
            demand=(abs(arm[:,0])+abs(arm[:,2]))/1000
            p=demand.argmax()
            Ptable.append(dict(case='arm_sum_Nm_'+absent,lost=tags[i],peak_axial_N=max(0,-down[:,i].min()),
                peak_shear_N=np.linalg.norm(force[:,:2],axis=1).max(),peak_equiv_N='',bolt='',**labels[p],
                peak_arm_sum_Nm=demand[p]))
            F+=force
            U+=np.cross([nodes[i,0]+8,-lever,h-z0],force)
        # Force on the external support is the inverse of the equivalent load on the wheel.
        flange('rigid_'+absent+'_'+side,-F[:1],-U[:1])
        flange('az_'+absent+'_'+side,-F,-U)
    if absent=='none':
        print('station down N',down[0])
        close(sum(down[0]),cases[0,0])
for r in Ptable:
    r.setdefault('at_eq_T_N','')
    r.setdefault('at_eq_V_N','')
    r.setdefault('peak_arm_sum_Nm','')
    if r['case'].startswith('arm_sum'):
        r['station']=r['lost'];r['lost']=''
    else:r['station']=''
save('flange',Ftable);save('stations',Stable);save('peaks',Ptable)
for start in ('test_1962N','all_on_one','caseB','rigid_none','rigid_'):
    for loss in (False,True):
        print(max((r for r in Ftable if r['case'].startswith(start)and (r['lost']!='none')==loss),key=lambda r:r['max_eq_N']))
m,x,y,z=state(wide)
xf=x+z*np.cos(np.radians(angle))
minx=(m*xf+(mass-m)*min(q[0]for q in boxes.values()))/mass
print('upper X, favorable X, deficit Nm',xf,minx,(minx-240)*mass*4.5*9.81/1000)
