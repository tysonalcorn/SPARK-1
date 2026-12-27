# SPDX-License-Identifier: MIT
from pathlib import Path
from math import sqrt,pi,cos,sin,hypot
from collections import Counter,defaultdict
import csv,sys
def read(p,n):
 with (p/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def eq(a,b,tol=1e-5):assert abs(float(a)-float(b))<tol,(a,b)
# Optional. Native files from exact held archives, CadQuery 2.7.0
import io,zipfile,hashlib,cadquery as cq
g,l,s=map(Path,sys.argv[1:])
def bread(f):
 with zipfile.ZipFile(f)as z:
  sh=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep')))
  K=dict(zip(z.read('order.txt').decode().splitlines(),sh.Solids(),strict=True))
  print(f.name,len(K),hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
  return K
def ext(q):
 b=q.BoundingBox()
 return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def common(a,b):return sum(q.Volume()for q in a.intersect(b).Solids())
assert (g/'G61.zip').read_bytes()==(l/'G61.zip').read_bytes()
a=bread(g/'G61.zip')
b=bread(l/'G61L40.zip')
print('Delta body identifiers in head trial vs G61',len(b.keys()-a.keys()),len(a.keys()-b.keys()))
q=cq.importers.importStep(str(g/'corner.step')).val().Solids()
tbl=read(g,'corner')
assert len(tbl)==len(q)==23
D={}
for r in tbl:
 bb=list(map(float,r['bounds'].split()))
 m=[h for h in q if max(abs(t-u) for t,u in zip(bb,ext(h)))<.001]
 assert len(m)==1,r
 eq(m[0].Volume(),r['mm3'],.005);assert m[0].isValid()
 D[r['id']]=m[0]
print('Corner STEP 23 extents, volumes and validity checks',flush=True)
for p in [a,b,D]:
 print('Key tops by station vs 90.8 mm roof',sorted((k,round(ext(v)[-1],3))for k,v in p.items() if k in ['RF_key','LF_key','RB_key','LB_key']))
print('Retraction space between opposed front motor bodies mm',round(ext(a['LF_motor'])[1]-ext(a['RF_motor'])[4],2))
for gap in (17,18,31):
 print('Inward motor travel mm and opposed motor volume mm3',gap,round(common(a['RF_motor'].translate((0,gap,0)),a['LF_motor']),3))
print('Corner key contact mm3 stub, tire',*[round(common(D['RF_key'],D['RF_'+k]),4)for k in ('stub','tire')],flush=True)
K=bread(s/'S59-K.zip')
T=bread(s/'guard_only.zip')
for prefix in ['RF','LF','RB','LB']:
 sign=1 if prefix[0]=='L' else -1
 x=176 if prefix[1]=='F' else -198
 m=K[prefix+'_Kunit']
 tools=[]
 for dx in (-32,32):
  for y in (161,187):
   ctr=(x+dx,sign*y,20)
   tool=cq.Solid.makeCylinder(8.5,87.65,ctr).cut(cq.Solid.makeCylinder(3.6,87.65,ctr))
   tools.append(round(common(m,tool),3))
 print('Socket x4 conflict mm3',prefix,tools)
 assert min(tools)>0
 for q in read(s,'guard_lag'):
  if q['station']!=prefix+'_':continue
  d=float(q['wheel_out'])
  v=common(m.translate((0,d*sign,0)),T[prefix+'_strap'])
  eq(v,q['mm3'],.001)
 print(prefix,'catch first sampled interference at 3.1 mm verified')

# A possible upper-service interface, tested only as an outer reservation.
# Retire sixteen old top bolts and nuts. Encapsulate pairs of lower hex heads in 6 mm pockets.
# Reserve the full plate exterior and top tool cylinders before cutting any pocket.
bb={k:tuple(float(r[j]) for j in 'xyzXYZ') for r in read(s,'master') for k in [r['id']]}
assert set(bb)==set(K)
for tag in ('RF','LF','RB','LB'):
 x=176 if tag[1]=='F'else -198;sg=-1 if tag[0]=='R'else 1
 for i in range(4):
  del bb[tag+'_mount'+str(i)],bb[tag+'_Knut'+str(i)]
def hit(shape):
 c=ext(shape)
 return sorted(n for n,b in bb.items() if all(min(b[j+3],c[j+3])-max(b[j],c[j])>1e-5 for j in range(3))and common(shape,K[n])>1e-4)
for shift in (0,.5):
 out=[]
 for tag in ('RF','LF','RB','LB'):
  x=176 if tag[1]=='F'else -198;sg=-1 if tag[0]=='R'else 1
  for dx in (-32,32):
   box=cq.Solid.makeBox(17,43,6,(x+dx-8.5,sg*174-21.5,107.65-shift))
   out.append(hit(box))
 print('Lower anti-rotation reservation 17 x 43 x 6, drop mm, pairs, conflicts',shift,len(out),sum(map(len,out)),sorted({k for l in out for k in l}))

