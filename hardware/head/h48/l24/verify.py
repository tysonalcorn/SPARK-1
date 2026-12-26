"""Read back, reconcile unchanged S45 members, check dimensions and unexpected result drift."""
from neck import *
from collections import Counter
import struct
def rows(n):return list(csv.DictReader(open(n+'.csv')))
def nv(n,d):return sum(float(q[d])for q in rows(n))
assert abs(nv('centres','g')-6080.165312)<.0001
assert abs(nv('table-mass','grams')-6844.494679)<.001
assert len(rows('fits'))==636 and all(float(r['mm3'])<1e-5 for r in rows('fits'))
assert not sum(int(q['clashes'])for q in rows('withdraw'))and len(rows('withdraw'))==188
assert Counter((r['tilt'],int(r['n'])>0)for r in rows('drift'))=={('0.12',False):128,('0.2',False):26,('0.2',True):6}
assert sum(int(r['hits'])>0 for r in rows('sequence'))==8
assert all(float(r['missing_mm3'])<1e-6 for r in rows('track'))
assert sum(int(r['passes_to_target'])for r in rows('threshold')if float(r['diam'])==1.6 and float(r['dz'])<=.45)==0
assert sum(int(r['passes_to_target'])for r in rows('threshold')if float(r['diam'])==1.6 and float(r['dz'])==.65)==3
assert nv('yaw-edge','volume')<.0001 and len(rows('turns'))==2883
print('digital result traps passed')
G=unpack('shield');B=unpack('core24')
assert len(G)==28 and len(B)==24
rt=[]
for name in ['shield','core24','route24']:
 S=read(name);U=cq.importers.importStep(name+'.step').val().Solids()
 assert len(S)==len(U),(name,len(S),len(U))
 for (k,q),v in zip(S.items(),U):
    valid=q.isValid()and v.isValid()
    d=max(abs(i-j)for i,j in zip(bb(q),bb(v)));dv=abs(vol(q)-vol(v))
    rt.append(dict(set=name,id=k,valid=valid,max_bound_delta_mm=d,delta_mm3=dv,release=0))
    if not valid or d>.01 or dv>.1:print('STEP CHECK',k,valid,d,dv)
save('roundtrip',rt);print('STEP',len(rt))
with zipfile.ZipFile('oriented.zip')as z:
 assert len(z.namelist())==8
 for r in rows('plates'):
    data=z.read(r['id']+'.stl')
    n=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+n*50
    V=np.asarray([struct.unpack_from('<9f',data,96+i*50)for i in range(n)]).reshape(-1,3,3)
    verts,T=np.unique(V.reshape(-1,3),axis=0,return_inverse=True)
    E=Counter((v[i],v[(i+1)%3])for v in T.reshape(-1,3)for i in range(3))
    assert all(E[(b,a)]==1 and E[(a,b)]==1 for a,b in E)
    assert sum(np.linalg.det(V))/6>0 and max(np.ptp(verts,axis=0))<150
    assert float(r['edge_after_half_mm'])>45
print('mesh verified')
for name,n in [('joint',2033),('bench',662)]:
 D=unpack(name);assert len(D)==n
 assert set(G)<=set(D)
 A=B|G if name=='joint' else G
 for k,q in A.items():
    assert abs(vol(q)-vol(D[k]))<.001 and D[k].isValid()
 if name=='joint':
    ids=set(zipfile.ZipFile('L23-draft.zip').read('order.txt').decode().splitlines())
    assert set(D)=={x for x in ids if not x.startswith(('driver_M3','J23_'))}|set(A)
    K={r['id']:r for r in rows('centres')}
    assert len(K)==678
    assert set(K)<=set(D)
 else:assert set(D)==set(r['id']for r in rows('table-mass'))
 print(name,len(D),'verified')
