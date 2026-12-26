from core import *
S=unpack('joint');V=unpack('vehicle')
assert len(S)==1964 and len(V)==1951
new={r['id']:r for r in csv.DictReader(open('s44-final.csv'))}
removed={r['id']for r in csv.DictReader(open('s44-retire.csv'))}
assert set(S)==set(V)-removed|set(new)
out=[]
for k,r in new.items():
    v=S[k]
    b=bb(v);box_delta=max(abs(x-y)for x,y in zip(b,map(float,r['bounds'].split()),strict=True))
    err=abs(vol(v)-float(r['volume']))
    out.append(dict(feature=k,mm3_delta=err,bounds_delta=box_delta,release=0))
save('coordination',out)
print('delta',max(q['mm3_delta']for q in out),max(q['bounds_delta']for q in out))
qs=unpack('finish')
stp=cq.importers.importStep('finish.step').val().Solids()
print('exchange',len(stp),len(qs))
assert len(qs)==len(stp)==132
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from scipy.optimize import linear_sum_assignment
def desc(v):
    assert v.isValid()
    p=GProp_GProps()
    BRepGProp.VolumeProperties_s(v.wrapped,p,1.e-8)
    return (*bb(v),abs(p.Mass()))
x=np.array([desc(q)for q in qs.values()]);y=np.array([desc(q)for q in stp])
cost=np.abs(x[:,None,:]-y[None,:,:])
i,j=linear_sum_assignment(cost.sum(axis=2))
print('max diffs',cost[i,j,:].max(axis=0))
save('studio-step',[dict(zone=list(qs)[a],ordinal=b,mm3_delta=cost[a,b,-1],mm_bounds=max(cost[a,b,:6]),release=0)for a,b in zip(i,j)])
