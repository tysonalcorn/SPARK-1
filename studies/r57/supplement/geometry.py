"""Offline exact G53 and L31 comparisons. Requires CadQuery 2.7 and original archives."""
from pathlib import Path
import zipfile,io,csv,hashlib
import cadquery as cq
def file(s,h):
 a=next(Path('.').glob('*'+s+'*.zip'))
 assert hashlib.sha256(a.read_bytes()).hexdigest()==h
 return zipfile.ZipFile(a)
l=file('L31','ca497b92a3335fd977f1ca316ad908e1e41aca5355fd00c32462b3465b6d944c')
g=file('G53','a953832685b71537beb86188b86407ca31bc1d895b8ed8452838f7d31fcc6193')
def rows(z,n):return list(csv.DictReader(io.StringIO(z.read(n+'.csv').decode())))
def brep(z,p):return cq.Shape.importBrep(io.BytesIO(z.read(p+'.brep'))).Solids()
def box(q):
 b=q.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def overlay(a,names):
 b={k:box(s) for k,s in a.items()}
 print('body count, width length height',len(b),[round(max(t[i+3]for t in b.values())-min(t[i]for t in b.values()),4)for i in (1,0,2)],flush=True)
 old=set(b)-set(names)
 print('insertions valid',sum(a[k].isValid() for k in names),len(names),flush=True)
 count=0;hits=[]
 for k in names:
  s=b[k]
  for j in sorted(old):
   t=b[j]
   if all(min(s[i+3],t[i+3])-max(s[i],t[i])>1e-5 for i in range(3)):
    count+=1
    v=sum(abs(x.Volume()) for x in a[k].intersect(a[j]).Solids())
    if v>1e-4:hits.append((k,j,round(v,6)))
  old.add(k)
 print('positive box candidates, overlaps',count,len(hits),hits[:9],flush=True)
p='studies/g53/results/'
f=rows(g,p+'vehicle')
a=dict(zip([r['id']for r in f],brep(g,p+'vehicle'),strict=True))
assert len(a)==2419
print('G53',flush=True)
print('bounds mismatch',sum(max(abs(i-j)for i,j in zip(box(a[r['id']]),map(float,r['bounds'].split())))>0.001 for r in f))
overlay(a,[r['id']for r in rows(g,p+'parts')if r['id']in a])
del a
k=zipfile.ZipFile(io.BytesIO(l.read('S51-L31.zip')))
a=dict(zip(k.read('order.txt').decode().splitlines(),brep(k,'assembly'),strict=True))
assert len(a)==2440
print('L31 on S51 EE53',flush=True)
overlay(a,[r['part'] for r in rows(l,'host31')])
