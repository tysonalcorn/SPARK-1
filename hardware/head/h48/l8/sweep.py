"""Conservative full yaw versus the parked arm. Lock conflict is an explicit negative control."""
from review import *
from math import sin,cos,hypot,pi,radians
def radii(b):
    x,y,z,X,Y,Z=b
    return hypot(max(x,-X,0),max(y,-Y,0)),hypot(max(abs(x),abs(X)),max(abs(y),abs(Y)))
def radial_limit(q,N=48):
    # N equally spaced enclosing tangent planes, four per rotation.
    return max(max(abs(bb(q.rotate((0,0,0),(0,0,1),360*i/N))[[0,1,3,4]]))for i in range(N//4))/cos(pi/N)
def intersect(q,r):
    return sum(abs(t.Volume())for t in q.intersect(r).Solids())
def run(dest):
    a,b,_=load()
    head={k:(q,r)for k,(q,r)in b.items()if r['frame']in ('R','P')}
    arm={k:np.fromstring(r['bounds_mm'],sep=' ') for k,(q,r)in a.items() if r['module']=='06-arm'}
    assert len(arm)==130 and len(head)==698
    # Whole web boxes include large voids. Partition each by a horizontal plane and verify volume closure.
    for key in ('G28_R_web1','G28_R_web-1'):
        whole=a[key][0];arm.pop(key)
        halves=[whole.intersect(cq.Solid.makeBox(1000,1000,900,(-500,-500,z)))for z in (0,900)]
        assert abs(sum(q.Volume()for q in halves)-whole.Volume())<.001
        for i,q in enumerate(halves):arm[key+'_'+('lo'if i==0 else'hi')]=bb(q)
    upper=b['B2_upper_1_1'][0];lower=b['B2_lower_1_1'][0];splice=b['B2_splice_1_1_924'][0]
    lug=b['L_lug_-1'][0];lock=b['B2_lock_-1'][0]
    j=[]
    for th in [0,.25,.5,1,2,5,-.25,-.5,-1,-2,-5]:
        h=upper.rotate((0,0,0),(0,0,1),th)
        p=lug.rotate((37,0,954),(37,1,954),th)
        j.append(dict(angle=th,yaw_upper_lower_mm3=round(intersect(h,lower),7),yaw_upper_splice_mm3=round(intersect(h,splice),7),pitch_lug_lock_mm3=round(intersect(p,lock),7)))
    emit(dest/'restraint.csv',j)
    assert not any(list(j[0].values())[1:]) and any(t['yaw_upper_lower_mm3']>0 for t in j) and any(t['pitch_lug_lock_mm3']>0 for t in j)
    print('locks',j[4],flush=True)
    # If an upper stay followed the rotating deck, would its outer corner meet the fixed shoulder?
    # This counterfactual rotates ONE member to identify another hard fault, never the physical assembly.
    rotor=b['B2_upper_-1_-1'][0]
    shoulder=a['G28_R_web1'][0]
    samples=[]
    for ang in np.arange(35,44.01,.25):
        test=rotor.rotate((0,0,0),(0,0,1),float(ang))
        samples.append(dict(yaw_deg=ang,mm3=round(intersect(test,shoulder),7),gap_mm=round(test.distance(shoulder),6)))
    emit(dest/'shoulder.csv',samples)
    print('shoulder worst',min(samples,key=lambda s:s['gap_mm']),flush=True)
    result=[]
    for k,(q,r)in head.items():
        t=np.fromstring(r['bounds_mm'],sep=' ');radius=radii(t)[1]+.001
        z,Z=t[2]-.001,t[5]+.001
        if radius>=180 and z<1045:radius=min(radius,radial_limit(q)+.001)
        for deg in range(6):
            # External comparison only. Internal restraints prohibit the trajectory.
            s=radians(deg) if r['frame']=='P'else 0.
            dx=max(abs(t[0]-37),abs(t[3]-37));dz=max(abs(z-954),abs(Z-954))
            dr=dx*(1-cos(s))+dz*sin(s)
            dh=dz*(1-cos(s))+dx*sin(s)
            def distance(item):
                name,v=item
                rv=radii(v)[0]-.001
                vertical=max(z-dh-v[5]-.001,v[2]-Z-dh-.001,0.)
                radial=max(rv-radius-dr,0.)
                return (hypot(vertical,radial),name,radial,vertical)
            best,n,x,y=min(map(distance,arm.items()))
            result.append(dict(head=k,frame=r['frame'],pitch_bound_deg=deg,arm=n,radial_mm=round(x,4),vertical_mm=round(y,4),separation_lower_mm=round(best,4)))
    emit(dest/'arm.csv',result)
    for deg in range(6):
        for mode in ['all','hull']:
            subset=[r for r in result if r['pitch_bound_deg']==deg and (mode=='all'or not r['head'].startswith(('B2_crown_','B2_upper_')))]
            worst=min(subset,key=lambda x:x['separation_lower_mm'])
            print(deg,mode,len(subset),worst['head'],worst['arm'],worst['separation_lower_mm'])
if __name__=='__main__':
    dest=Path(sys.argv[1]);dest.mkdir(exist_ok=True,parents=True);run(dest)
