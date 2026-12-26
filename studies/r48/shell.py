"""Mesh geometry, service-table status, revised elbow versus complete retained vehicle."""
from paired import *
from functools import lru_cache
z=zipfile.ZipFile('inputs/SPARK-1-S44-review.zip')
s=lambda n:z.read('studies/s44/'+n)
g=zipfile.ZipFile('inputs/SPARK-1-G44-review.zip')
r=lambda n:g.read('studies/g44/results/'+n)
mesh=zipfile.ZipFile(io.BytesIO(s('slice/oriented.zip')))
for part in csvs(s('slice/plates.csv')):
 n=part['id'];d=mesh.read(n+'.stl');assert sha(d)==part['mesh_sha256']
 dt=np.dtype([('normal','<f4',(3,)),('v','<f4',(3,3)),('flags','<u2')])
 rec=np.frombuffer(d,dt,offset=84)['v'].astype(float)
 assert len(rec)==int(part['triangles'])==int.from_bytes(d[80:84],'little')
 a,b,c=rec.transpose((1,0,2));vol=np.einsum('ij,ij->',a,np.cross(b,c))/6
 bounds=np.ptp(rec.reshape((-1,3)),axis=0)
 edges=collections.Counter((tuple(e),tuple(f))for p in rec for e,f in zip(p,p[[1,2,0]]))
 misses=sum(not(c==1 and edges[y,x]==1)for (x,y),c in edges.items())
 print(n,len(rec),'signed volume',round(vol,5),'bounds',bounds,'unpaired or repeated directed edges',misses)
 assert max(abs(bounds-np.fromstring(part['mm_xyz'],sep=' ')))<.01
print('profiles',len(csvs(s('slice/profiles.csv'))))
for label,raw in [('G44 detached',r('fixture_fit.csv')),('S44 detached',s('table/checks.csv'))]:
 a=csvs(raw)
 if 'yaw'in a[0]:print(label,len(a),sorted(collections.Counter((x['yaw'],x['clears'])for x in a).items()))
 else:print(label,len(a),'declared/modeled witnesses',sum(int(q['expect_hit'])for q in a),sum(bool(q['interference'])for q in a))
j=parts('joint')
old={k for k in j if any(k.endswith(f)for f in ('G28_U_channel','G28_F_yoke','V25_dist_shell'))or 'G28_E_'in k}
print('retiring',len(old),sorted(old)[:3])
assert len(old)==20
u=dict(zip([q['id']for q in csvs(r('elbow.csv'))],cq.Shape.importBrep(io.BytesIO(r('elbow.brep'))).Solids(),strict=True))
@lru_cache(None)
def b(s):
 x=s.BoundingBox();return [(x.xmin,x.xmax),(x.ymin,x.ymax),(x.zmin,x.zmax)]
pairs=[]
for name,obj in u.items():
 for k,ob in j.items():
  if k in old:continue
  if all(min(hi,end)>max(lo,start)+1e-6 for (lo,hi),(start,end)in zip(b(obj),b(ob))):
   vol=sum(abs(t.Volume())for t in obj.intersect(ob).Solids())
   pairs.append(dict(id=name,other=k,mm3=round(vol,5)))
print('Incoming vs retained',len(u),len(j)-len(old),'narrow',len(pairs),'hits',[v for v in pairs if v['mm3']>.0001])
put('elbow-transfer',pairs)
