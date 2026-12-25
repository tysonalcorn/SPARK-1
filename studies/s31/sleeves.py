"""Upper mass envelope to through-sleeve and bolt groups. No contact or strength release."""
from shared import *
from math import pi,sqrt,hypot
nodes=np.array([[-94,138.175],[94,138.175],[-94,-138.175],[94,-138.175]])
A=np.vstack([np.ones(4),nodes.T])
C=np.stack([np.tile([1,0],4),np.tile([0,1],4),np.stack([-nodes[:,1],nodes[:,0]],1).ravel()])
def split(L,K,load):
    J=K[:,None]*L.T
    R=J @ np.linalg.solve(L @ J,load.T)
    assert np.max(abs(L @ R-load.T))<1.e-4
    return R.T
def wrench(r,u,w,t,h):
    m,x,y,z=[float(r[k])for k in ('S31_kg','x_mm','y_mm','z_mm')]
    v=1.5*9.81*m
    fx,fy,d=u*v*math.cos(math.radians(t)),u*v*math.sin(math.radians(t)),w*v
    return [d,d*x+(z-h)*fx,d*y+(z-h)*fy,fx,fy,x*fy-y*fx]
data=read(D/'states.csv')
sets=[(r,u,w,t) for r in data for u,w in ((0,1),(1,1),(2,1),(3,1),(3,3),(0,-3)) for t in (range(-180,180,2) if u else (0,))]
wide=next(r for r in data if r['tier']=='wide'and r['removed_kg']=='0')
sets.insert(0,(wide,3,3,-math.degrees(math.atan2(62,125))))
cases=np.array([wrench(*r,158)for r in sets])
tags=['L0','L1','R0','R1']
# Inner/outer plate centerlines, X and Z in plane. Caster end blocks are secondary ties only.
links=stations+[(x+d,155) for x in casters for d in (-16,16)]
x,z=np.array(links).T;z=z-141
g=np.vstack([np.ones(8),-z,x])
p=np.stack([np.tile([1,0],8),np.tile([0,1],8),np.stack([z,-x],1).ravel()])
span=(198.0625+206)/2-138.175
area=pi/4*(19.05**2-12.954**2)
mod=pi*(19.05**4-12.954**4)/(32*19.05)
result=[]
def resolve(side,loss,load,moment):
    # Local coordinates x forward, y out, z up. At the far plate take all translation and normal couples.
    # Separate limit pins at the inboard end and reacts the lever as sleeve bending at the outboard end.
    X,Y,Z=load.T;Mx,My,Mz=moment.T
    for c in (0,.25,1):
        for missing in (-1,0,1,2,3):
            k=np.array([1.]*4+[c]*4)
            if missing>=0:k[missing]=0
            # An outward load from the inner side compresses the spacer. A negative value is tensile in the bolt.
            tension=-split(g,k,np.stack([Y,Mx,Mz],1))
            near=-split(g,k,np.stack([Y,Mx+span*Z,Mz-span*X],1))
            sh=split(p,np.repeat(k,2),np.stack([X,Z,My],1)).reshape(-1,8,2)
            V=np.linalg.norm(sh,axis=2)
            vs=V[:,:4];t=tension[:,:4]
            eq=np.hypot(np.maximum(t,0),np.sqrt(3)*vs)
            i,j=np.unravel_index(eq.argmax(),eq.shape)
            limb=np.max(vs,axis=1)
            b=vs*span/mod
            vm=np.hypot(b+np.maximum(0,-near[:,:4])/area,sqrt(3)*1.6*vs/area)
            result.append(dict(side=side,absent=loss,extra_tie_k=c,missing_sleeve=missing,
               M12_equiv_N=round(eq[i,j],3),near_M12_equiv_N=round(np.hypot(np.maximum(near[:,:4],0),np.sqrt(3)*vs).max(),3),critical=j,deg=round(sets[i][3],3),M12_axial_N=round(t.max(),3),
               end_compression_N=round((-t).max(),3),main_shear_N=round(limb.max(),3),
               bearing_MPa=round(limb.max()/19.05/3,4),radial_bend_MPa=round(b.max(),3),
               fixed_fixed_bend_MPa=round(.5*b.max(),3),cantilever_VM_MPa=round(vm.max(),3),
               end_tie_equiv_N=round(np.hypot(np.maximum(0,tension[:,4:]),sqrt(3)*V[:,4:]).max(),3)))
for missing in ['none',*tags]:
    k=np.array([i!=missing for i in tags],float)
    rr=split(A,k,cases[:,:3])
    ss=split(C,np.repeat(k,2),cases[:,3:]).reshape(-1,4,2)
    for side,d,sel in [('L',1,[0,1]),('R',-1,[2,3])]:
        force=np.zeros((len(cases),3));moment=force.copy()
        for j in sel:
            f=np.column_stack([ss[:,j,0],d*ss[:,j,1],-rr[:,j]])
            force+=f
            moment+=np.cross([nodes[j,0],-span,158-141],f)
        resolve(side,missing,force,moment)
out('sleeves',result)
for a in [0,1]:
    for b in [0,1]:
        rows=[r for r in result if (r['absent']!='none')==bool(a) and (r['missing_sleeve']!=-1)==bool(b)and r['extra_tie_k']==0]
        print('loss',a,b,*[max(r[k]for r in rows)for k in ['M12_equiv_N','main_shear_N','bearing_MPa','fixed_fixed_bend_MPa','cantilever_VM_MPa']])
# Independent 3-point reactions for six candidate mass states and three reference levels.
ends=[]
for state in data:
    for h in (147,208,315):
        base=np.array([[-62,125],[62,125],[-62,-125],[62,-125]])
        for lost in range(4):
            ix=[j for j in range(4)if j!=lost]
            for shift in (0,-10,10):
                for target in ([None]if not shift else [j for j in ix if j>=2]):
                    coord=base[ix].copy()
                    if shift:coord[ix.index(target),0]+=shift
                    L=np.vstack([np.ones(3),coord.T])
                    W=np.array([wrench(state,3,3,theta,h)[:3]for theta in (0,90,180)]).T
                    R=np.linalg.solve(L,W)
                    center=(R[:,0]+R[:,2])/2
                    G=R[:,:2]-center[:,None]
                    for j,n in enumerate(ix):
                        if n==target or np.linalg.norm(G[j])<1.e-7:continue
                        vals=center-G @ G[j]/np.linalg.norm(G[j])
                        if shift and vals[ix.index(target)]<0:continue
                        ends.append(dict(Z=h,tier=state["tier"],removed_kg=state["removed_kg"],lost=tags[lost],post=tags[n],shifted=tags[target]if shift else '',dx=shift,
                            axial_N=round(-vals[j],4)))
out('positions',ends)
for h in (147,208,315):print(h,max(r['axial_N']for r in ends if r['Z']==h))
