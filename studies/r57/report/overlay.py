"""R57. Optional offline CadQuery 2.7 diagnostics using complete original study inputs.
Pass public R54 root, extracted S52/studies/s52, extracted L32. No merged machine export.
"""
import csv,sys,zipfile,io
from pathlib import Path
import cadquery as cq
root=Path(sys.argv[1])/'studies/r54/native'
s=Path(sys.argv[2])
l=Path(sys.argv[3])
def tab(p):return list(csv.DictReader(p.open()))
def unpack(f):
 with zipfile.ZipFile(f)as z:
  k=z.read('order.txt').decode().splitlines()
  assert len(set(k))==len(k)
  return dict(zip(k,cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def box(q):
 b=q.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def geom(x):return tuple(round(y,4) for y in (*box(x),x.Volume(),*x.Center().toTuple()))
def check(sh,a,ignore=()):
 b=box(sh);cand=[];hits=[]
 for n,q in a.items():
  if n in ignore:continue
  c=boxes[n]
  if all(min(b[i+3],c[i+3])-max(b[i],c[i])>1e-5 for i in range(3)):
   cand.append(n)
   v=sum(abs(k.Volume())for k in sh.intersect(q).Solids())
   if v>1e-4:hits.append((n,round(v,6)))
 return sorted(cand),sorted(hits)
def test(shifts,fixed):
 total=0;hit=[]
 for k in sorted(shifts):
  c,h=check(shifts[k],fixed)
  total+=len(c)
  if h:hit.append((k,h))
  fixed[k]=shifts[k]
 print(len(shifts),'changed or inserted, pairs, collisions',total,len(hit),hit[:4],flush=True)
a=unpack(s/'out/quad.zip')
print('S52 with both control banks',len(a))
names=set(r['id']for r in tab(s/'out/bank_mass.csv'))|set(r['id']for r in tab(s/'out/EE54_delta.csv')if r['action']=='add')
assert len(names)==102 and names<=set(a)
boxes={k:box(q)for k,q in a.items()}
test({k:a[k]for k in names},{k:v for k,v in a.items()if k not in names})
d={k:geom(q)for k,q in unpack(l/'S52-complete.zip').items()if box(q)[5]>720}
u=unpack(l/'S52-L32.zip')
t={k:geom(q)for k,q in u.items()if box(q)[5]>720}
orig={k:geom(q)for k,q in a.items()if boxes[k][5]>720}
dif=[k for k in set(orig)|set(d)if d.get(k)!=orig.get(k)]
print('upper host above Z720 matches source by ID, bounds, volume and first moment',len(orig),len(dif),sorted(dif)[:6])
assert not dif
gone={k for k in d if t.get(k)!=d[k]};add={k:u[k]for k in t if d.get(k)!=t[k]}
for k in gone:del a[k];del boxes[k]
assert set(a).isdisjoint(add)
boxes.update({k:box(x)for k,x in add.items()})
print('upper retirements incl shared-name replacements',len(gone),'min changed Z',min(boxes[k][2]for k in add))
test(add,a)
print('conditional mixed IDs',len(a),'width length height',[round(max(b[i+3]for b in boxes.values())-min(b[i]for b in boxes.values()),5)for i in (1,0,2)])
a0=cq.Shape.importBrep(str(root/'base-batteries.brep')).Solids()
for n in ('B49_M4_0_244.5','B49_M4_0_309'):
 q=a0[int(next(i for i in tab(root/'order.csv')if i['id']==n)['solid_index'])]
 print(n,'in combined set',n in a,'M4 grams',round(q.Volume()*.00785,6))
 x,y,z,X,Y,Z=box(q)
 print('test position positive box neighbors',check(q,a)[0])
 for dz in (0,.5,3,7,12,25,50):
  h=check(q.translate((0,0,dz)),a)[1]
  if h:print('collision dz',dz,h)
 for H in (45,56.3,57,100):
  r=check(cq.Solid.makeCylinder(3.5,H,((x+X)/2,(y+Y)/2,Z)),a)
  print('vertical driver length mm, hits',H,r[1])
print('No retention, continuous torque or physical release.')

