"""Supplementary partial-failure recheck and service gauges, no device interfaces."""
from base import *
import tempfile
def step(file,keys):
 t=cq.importers.importStep(str(file)).val().Solids()
 assert len(keys)==len(t),(file,len(keys),len(t))
 lookup={}
 data=[]
 for s in t:
    x=s.Center();data.append((s,[x.x,x.y,x.z],s.Volume(),bb(s)))
 for q in keys:
    if 'bounds' in q:
       b=[float(q[i])for i in 'xyz']
       d,i=min((max(abs(x-y)for x,y in zip(c,b)),i)for i,(_,c,vol,w)in enumerate(data))
    else:
       b=list(map(float,q['aabb'].split()))
       d,i=min((max(abs(float(q['vol'])-vol)/vol,min(max(abs(x-y)for x,y in zip(w,b)),1) if not q['id'].endswith('tail')else 0),i)for i,(_,c,vol,w)in enumerate(data))
    assert d<.002,(d,q,data[i][1:])
    lookup[q['id']]=data.pop(i)[0]
 return lookup
new=step(P/'D49.step',read(O/'D49.csv'))
t=new['retaining_fork']
newfork=t.cut(box([148.9,208.9,253.25,189.1,231.99,336.75]))
# Through the last 0.01 to leave no interfering ledge
newfork=t.cut(box([149,208.9,253.25,189,232,336.75]))
assert newfork.isValid()and len(newfork.Solids())==1
cq.exporters.export(newfork,str(P/'forkB.step'))
result=[]
for r in [0,.25,.5,.75,1,1.5]:
 for motion in [0,.5,1,2,8,16]:
    for dz in [1,-1]:
        g=box([150-r,210-r,254-r+(motion*dz if dz<0 else 0),188+r,230+r,336+r+(motion*dz if dz>0 else 0)])
        rear=new['backing'].intersect(g).Volume()
        fork=newfork.intersect(g).Volume()
        result.append(dict(tol=r,displacement=motion*dz,toward=dz,rear_mm3=rear,fork_mm3=fork,hard_contact=int(max(rear,fork)>.0001),
            removed_g=(t.Volume()-newfork.Volume())*.0014))
write('forkB',result)
# Deterministic grid of axis-aligned package reservations including lead and tool allowances.
import numpy as np,itertools
gauge=[]
a=np.array([list(map(float,v['bounds'].split()))for v in rows('vehicle')])
for label,mn,mx in [('U',[-216,-331,318],[246,-166,510]),('D',[-186,172,358],[240,276,492]),('cage',[-145,-146,247],[145,146,675])]:
 for whd in itertools.permutations([276,105,49]):
    n=np.array([(q-l-w)//5+1 for l,q,w in zip(mn,mx,whd)])
    tests=0;clear=0
    if min(n)>0:
        occupied=np.zeros(tuple(n),bool)
        for p in a:
            l=np.maximum(0,np.floor((p[:3]-np.array(mn)-whd)/5)+1).astype(int)
            h=np.minimum(n,np.ceil((p[3:]-np.array(mn))/5)).astype(int)
            if min(h-l)>0:occupied[tuple(slice(i,j)for i,j in zip(l,h))]=1
        tests=occupied.size;clear=int(np.sum(~occupied))
    gauge.append(dict(bay=label,dims=raw(whd),min_corner=raw(mn),maximum=raw(mx),positions=tests,AABB_clear=clear))
write('yaw_slots',gauge)
print('removed',result[0]['removed_g'],'grid points',sum(x['positions']for x in gauge),'free',sum(x['AABB_clear']for x in gauge))
