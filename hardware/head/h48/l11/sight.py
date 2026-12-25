"""Visibility, angular sensitivity and floor footprints with parked G35 plus L11 mounts."""
from pods import *
def basis(a,e):
    x,y=optic.vec(a)
    c,s=optic.vec(e)
    return np.array([[c*x,c*y,-s],[-y,x,0],[s*x,s*y,c]])

def near(body):
    nodes=stations()
    sky=[]
    for inset in (0,3):
        for radius in [290,300,310,325,350,400]:
            blind=[]
            for i in range(1440):
                target=radius*optic.vec(i/4)+[-8,0]
                for unit,(x,y,z)in mount.CEN.items():
                    start=np.array((x-np.sign(x)*inset,y,z+29.8))
                    v=np.r_[target-start[:2],0]
                    dist=np.linalg.norm(v)
                    if dist>=50 and body(start,v,{'Laser'+unit},high=dist)[1]=='.':break
                else:
                    best=(1e9,'-',1e9)
                    for k,(o,a,e)in nodes.items():
                        if e:continue
                        u,t,_=basis(a,e)
                        v=np.r_[target-np.array(o[:2]),0.]
                        if v@u<40 or v@u>300:continue
                        sight=np.array(o)
                        if any(body(sight+dy*t,v-dy*t,high=np.linalg.norm(v-dy*t))[1]!='.'for dy in [-1.5,1.5]):continue
                        edge=abs(v@t)+1.5
                        score=degrees(atan2(edge,v@u))
                        stress=1+degrees(atan2(edge+1,v@u-1))
                        best=min(best,(score,k,stress))
                    blind.append((i,*best))
            summary=dict(radius=radius,inset=inset,points=1440,both_miss=len(blind),integer_miss=sum(i%4==0 for i,*_ in blind))
            for bound,idx in [(9,1),(8,1),(9,3)]:
                miss=[v[0]for v in blind if v[idx]>bound]
                key=('stress'if idx==3 else'axis')+str(bound)
                summary[key]=len(miss)
                summary[key+'_integer']=sum(i%4==0 for i in miss)
                summary[key+'_quarter_index']=optic.spans(miss)
            sky.append(summary)
            if radius==300 and not inset:
                emit(Q/'pole.csv',[dict(deg=i/4,best=k,window_max_deg=round(a,4),stress_deg=round(g,4))for i,a,k,g in blind])
            print('near',list(summary.values())[:11],flush=True)
    emit(Q/'near.csv',sky)

def floors(body):
    data=[]
    for k,(p,a,e)in stations().items():
        if not e:continue
        u,t,n=basis(a,e)
        for cone in [0,9,12]:
            targets=[]
            blocks=[]
            for j in [0]if not cone else range(0,360,5):
                x,y=optic.vec(j)
                v=u+tan(radians(cone))*(x*t+y*n)
                for dy in [-1.5,1.5]:
                    o=np.array(p)+dy*t
                    q=o-v*o[2]/v[2]
                    targets.append(q)
                    hit=body(o,v,high=np.linalg.norm(q-o))[1]
                    if hit!='.':blocks.append(hit)
            A=np.abs(np.array(targets))
            lead=np.min(A[:,0])-(240 if k[0]=='F'else 256)
            # A sensitivity, assuming a perpendicular, full-width straight drop only.
            reserve=lead-3-3*tan(radians(25+cone))
            data.append(dict(site=k,half=cone,rays=len(targets),hits=len(blocks),blockers=' '.join(sorted(set(blocks))),
                       x_min=round(min(A[:,0]),3),x_max=round(max(A[:,0]),3),y_min=round(min(A[:,1]),3),y_max=round(max(A[:,1]),3),
                       lead_min=round(lead,3),net_after_pose=round(reserve,3)))
    emit(Q/'floor.csv',data)
    timing=[]
    for t in [0.08,.16,.24]:
        for v in [.10,.15,.25,.35]:
            for dec in [.35,.6]:
                halt=1000*(v*t+v*v/(2*dec))+10
                timing.append(dict(delay_ms=round(t*1000),speed=v,decel=dec,stop_margin10=round(halt,3),
                  **{term:round(min(i['net_after_pose']for i in data if i['half']==12 and i['site'][0]==term)-halt,3)for term in ['F','A']}))
    emit(Q/'stop.csv',timing)

def cargo(p,b):
    # Remove movable cover group only from the optical model. No service authority.
    fixed={k:q for k,q in p.items()if optic.moving(k)is None and k not in optic.TRIM}
    boom={k:q for k,q in p.items()if optic.moving(k)!=None}
    body=optic.rays(fixed,b)[0]
    deck,owner=body([267,-221,550],np.array([0,0,-1]))
    assert owner=='TR_pan'and abs(deck-92)<1e-4
    loads=[0,40,50,60,65,70,80,292]
    gauges={ht:box(230,336,-198,-120,458,458+ht)for ht in loads if ht}
    states={}
    for name,angles,joints in optic.joints():
        if name=='fold':
            neutral,axes=angles,joints
            temp=boom
        else:
            temp={}
            for k,q in boom.items():
                i=optic.moving(k)
                x,z=axes[i]
                dx,dz=joints[i]-axes[i]
                temp[k]=q.rotate((x,0,z),(x,-1,z),angles[i]-neutral[i]).translate((dx,0,dz))
        states[name]=optic.rays(temp,{})[0]
    ranges={h:optic.rays({str(h):q},{})[0] for h,q in gauges.items()}
    def masks(o,v,skip,limit):
        t=body(o,v,skip,high=limit)[1]!='.'
        if t:return np.ones((4,len(loads)),bool)
        obscured=np.array([fn(o,v,high=limit)[1]!='.'for fn in states.values()])
        payload=np.array([False]+[fn(o,v,high=limit)[1]!='.'for fn in ranges.values()])
        return obscured[:,None]|payload
    data=[]
    # Compute a static reach mask common to both distance slices and the two tilt cases.
    for radius in [350,500,1000,2000]:
        for case,planes in [('level',[(0,0)]),('five',[(0,0),(-2,-1.5),(-2,1.5),(2,-1.5),(2,1.5)]),('low',[(-6.9,-1.5)])]:
            samples=[]
            for i in range(360):
                pt=radius*optic.vec(i)+[-8,0]
                invalid=[]
                for k,(x,y,h)in mount.CEN.items():
                    d=np.linalg.norm(pt-[x,y])
                    screen=np.zeros((4,len(loads)),bool)
                    for drop,slope in planes:
                        direction=np.r_[pt-[x,y],d*tan(radians(slope))]
                        screen|=masks(np.array([x,y,h+29.8+drop]),direction,{'Laser'+k},np.linalg.norm(direction))
                        if np.all(screen):break
                    invalid.append(screen)
                    if not np.any(screen):break
                samples.append(np.logical_and.reduce(invalid))
            for i,label in enumerate(states):
                for j,h in enumerate(loads):
                    missed=np.flatnonzero(np.array(samples)[:,i,j])
                    data.append(dict(radius=radius,plane=case,arm=label,height=h,hidden=len(missed),angles=optic.spans(missed)))
    emit(Q/'cargo.csv',data)
    out=[]
    for channel,y in [('left',47.5),('right',-47.5)]:
        for x,m in [(26,0),(21.45,3)]:
            o=mount.world([x,y,0])
            fail=np.zeros((4,len(loads)),int)
            for i in range(-16,17):
                for j in range(-9,10):
                    v=mount.world((1,i/16*tan(radians((90+m)/2)),j/9*tan(radians((64+m)/2))),False)
                    assert abs(v[2])<1.2 and v[0]>.7
                    fail+=masks(o,v,{'Depth'},2000)
            for i,label in enumerate(states):
                for j,h in enumerate(loads):
                    out.append(dict(channel=channel,extra=m,arm=label,height=h,hidden=fail[i,j],tested=627))
    emit(Q/'stereo.csv',out)

def run(src,ref):
    p,b,*_=study(src,ref)
    p,b,d=merged(p,b)
    # Floor screen includes caster sweep limits. Keep motion and tooling gauges separate.
    base={k:q for k,q in p.items() if k!='H9_GL_guard_PC'and not(k.startswith('G25_')and k.endswith('_tool'))}
    floors(optic.rays({k:q for k,q in base.items()if b[k][2]<161},b)[0])
    near(optic.rays({k:q for k,q in base.items()if b[k][2]<540 and b[k][5]>465},b)[0])
    cargo(base,b)
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
