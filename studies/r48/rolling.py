"""S44 low N40 alternative, on L22 geometry, removing old running gear before G44 four-wheel study."""
from paired import *
import tempfile
from functools import lru_cache
S=zipfile.ZipFile('inputs/SPARK-1-S44-review.zip')
G=zipfile.ZipFile('inputs/SPARK-1-G44-review.zip')
sr=lambda x:S.read('studies/s44/results/'+x)
gr=lambda x:G.read('studies/g44/results/'+x)
g=csvs(gr('pod_space.csv'))
pods=dict(zip([r['id']for r in g],cq.Shape.importBrep(io.BytesIO(gr('pod_space.brep'))).Solids(),strict=True))
for r in g:assert abs(pods[r['id']].Volume()-float(r['mm3']))<.01
Z=zipfile.ZipFile(io.BytesIO(sr('N40-alternate.zip')))
with tempfile.TemporaryDirectory()as d:
 path=Path(d)/'unit.step';path.write_bytes(Z.read('N40-alternate.step'))
 unit=dict(zip(Z.read('order.txt').decode().splitlines(),cq.importers.importStep(str(path)).val().Solids(),strict=True))
retire={r['id']for r in tab('s43-zones')if r['group']=='02-carriers'}
d=parts('joint')
for r in csvs(sr('N40-crosswalk.csv')):
 if r['action']=='remove':del d[r['id']]
 else:
  assert r['id']not in d
  d[r['id']]=unit[r['id']]
for k in retire: del d[k]
print('S44 L22 N40 gauge less old running gear',len(d),'new gauges',len(pods))
assert len(d)==1900
@lru_cache(None)
def bounds(q):
 b=q.BoundingBox()
 return [(b.xmin,b.xmax),(b.ymin,b.ymax),(b.zmin,b.zmax)]
rows=[]
def check(tag,part,obs):
 for k,q in obs.items():
  if all(min(a,b)>max(c,e)+1e-5 for (c,a),(e,b) in zip(bounds(part),bounds(q))):
   v=sum(abs(u.Volume()) for u in part.intersect(q).Solids())
   if v>1e-5:rows.append(dict(probe=tag,obstacle=k,mm3=round(v,6)))
for k,p in pods.items(): check(k,p,d)
print('G44 wheel collisions',rows)
for tag,x,l in [('N20 X26',-115,282),('withdraw rear',-530,697),('withdraw front',-115,645)]:
 check(tag,cq.Solid.makeBox(l,186,99,(x,-93,36)),d|pods)
 h=[r for r in rows if r['probe']==tag]
 print(tag,len(h),[r['obstacle']for r in h])
put('rolling',rows)
