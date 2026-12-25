"""Reaction polygon upper bounds on actual B and X sketches. No load rating."""
from common import *
from math import tan,radians
from scipy.spatial import ConvexHull
def get(label,name):
    return view(out/(label+'.zip'),name,[r['id']for r in read(out/(label+'.csv'))if r['view']==name])
body=get('revisionB','initial')
variant=get('benchX','dock')
swap={r['id']:r for r in read(g/'results/carrier.csv')if r['scope']=='swap'}
def point(kg,xyz):return np.array([1,*xyz])*kg
def at(p,m):return point(m,p.Center().toTuple())
X2=get('portsX2','docked')
base=sum(at(body[k],float(d['kg']or 0))if k!='drawbar'else at(body[k],body[k].Volume()*2.7e-6) for k,d in swap.items())
def weigh(k):
    q=variant[k]
    if k=='padded':return at(q,5.3)
    if k in ['tray','bar','lid']:return at(q,q.Volume()*2.70e-6)
    if k.startswith(('lid_','coupler_')):return at(q,q.Volume()*7.85e-6)
    return np.zeros(4)
alt=sum(weigh(k) for k in variant)
portSum=sum(at(X2[r['id']],float(r['kg'])) for r in read(out/'port-parts.csv')if r['kg']!='TBD')
complete=alt-weigh('lid')+portSum
outcomes=[]
inventory=[]
footprint=[]
for name,group,payload,length in [('B',body,base,250),('X',body|variant,alt,278),('X2',body|X2,complete,278)]:
    # Nominal reaction stripes. Determine actual axial interruptions
    # 0.01 mm below bearing faces and inset each end another 3 mm.
    for k,y,z,mode in [('heel_L',66,249,'body'),('heel_R',-66,249,'body'),
                       ('liner_-1',88,249,'body'),('liner_-1',-88,249,'body'),
                       ('liner_1',88,249,'body'),('liner_1',-88,249,'body'),
                       ('tongue',37,248.7,'bed'),('tongue',-37,248.7,'bed'),
                       ('cage_L',87,248.5,'left'),('cage_R',-87,248.5,'right')]:
        ray=cq.Edge.makeLine((-125,y,z-.01),(590,y,z-.01))
        cut=group[k].intersect(ray)
        for edge in cut.Edges():
            low,high=extent(edge)[[0,3]]
            if high-low<6:continue
            footprint.append(dict(name=name,mode=mode,id=k,y=y,z=z,low=round(low,4),high=round(high,4),release=0))
    fork=sum(at(group[k],group[k].Volume()*7.85e-6)for k in ['fork_tip','keeper','keeper_nut','pin','tow_224','tow_244'])
    strap=at(group['serpentine'],group['serpentine'].Volume()*2.81e-6)
    lead=point(.5,[160,60,370])
    states=[('bare',payload),('leads',payload+lead),('fork',payload+lead+fork),('unsupported link',payload+lead+fork+strap)]
    for case,p in states:
        x,y,z=p[1:]/p[0]
        inventory.append(dict(name=name,case=case,kg=p[0],x=x,y=y,z=z,release=0))
    for fault,lost in [('baseline',set()),('blade',{'bed'}),('blade and left',{'bed','left'}),
             ('blade and right',{'bed','right'}),('station',{'bed','left','right'})]:
        data=[]
        for dx in range(406):
            pts=[]
            for entry in footprint:
                if entry['name']!=name or entry['mode']in lost:continue
                x=max(entry['low']+3,dx-112)
                t=min(entry['high']-3,dx-118+length)
                if t>x:pts.extend([[x,entry['y']],[t,entry['y']]])
            E=ConvexHull(pts).equations if len(pts)>=4 and len(set(y for x,y in pts))>=2 else None
            for case,p in states:
                x,y,z=p[1:]/p[0]
                if E is None:
                    data.append((case,dx,None,None))
                else:
                    val=-E[:,2]-E[:,:2]@[dx+x,y]
                    tol=3+abs(z-249)*tan(radians(1))
                    adverse=val-abs(E[:,:2])@(tol+np.array([20,5])*56/(9.80665*p[0]))
                    data.append((case,dx,float(min(val)),float(min(adverse))))
        for case,p in states:
            sample=[r for r in data if r[0]==case]
            val=[r[3]for r in sample if r[3]!=None]
            outcomes.append(dict(name=name,fault=fault,case=case,trials=len(sample),
                no_polygon=406-len(val),static_fail=sum(r[2]is None or r[2]<=0 for r in sample),
                adverse_fail=sum(r[3]is None or r[3]<=0 for r in sample),least=min(val) if val else '',release=0))
save(out/'stripes.csv',footprint)
save(out/'support.csv',outcomes)
save(out/'masses.csv',inventory)
print([(r['name'],r['kg'])for r in inventory])
for r in outcomes:
    if r['fault']=='blade':print(r['name'],r['case'],r['adverse_fail'],r['least'])
