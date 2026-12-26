"""Read-only numerical and STEP checks. Use --step for geometry re-imports."""
import csv,hashlib,zipfile,sys,math,collections
from pathlib import Path
def rows(k):return list(csv.DictReader(open(k+'.csv')))
def sha(b):return hashlib.sha256(b).hexdigest()
if '--step'in sys.argv:
 import cadquery as cq
 for k in 'base link sleeves mesh-sectors feeds facings section_leads'.split():
    n=len(Path(k+'.txt').read_text().splitlines())
    shapes=cq.importers.importStep(k+'.step').val().Solids()
    print(k,n,len(shapes),sum(not q.isValid() for q in shapes))
    assert len(shapes)==n and all(q.isValid()for q in shapes)
for g in ['input','pins']:
 for r in rows(g):
    p=Path(r['file'])
    assert sha(p.read_bytes())==r['sha256'],p
with zipfile.ZipFile('oriented.zip')as z:
 for r in rows('plates'):assert sha(z.read(r['id']+'.stl'))==r['mesh_sha256']
def order(n):
 with zipfile.ZipFile(n+'.zip')as z:
    assert not z.testzip()
    c=z.read('order.txt').decode().splitlines()
    assert len(set(c))==len(c)
    return set(c)
for k,t in [('table26',698),('stationary26',2162),('reject26',2178),('L26',2165),('f-S47-narrow',2113)]:
    assert len(order(k))==t
assert order('table26')==order('table')
s=order('f-S47')
for q in rows('S48-delta'):
 k=q['id']
 if q['operation']=='remove':s.remove(k)
 else:assert k not in s;s.add(k)
assert s==order('reject26')
assert len(rows('S48-delta'))==122
for k,N,f,c in [('panels-test',88,'count',16),('staging',64,'count',8),('fit-final',55,'count',1),('closed',188,'count',2),('link-fit',14,'count',0),('L25-drift2',240,'n',6),('points',12,'inside',6),('lateral',22,'count',2),('approaches',24,'count',9),('wires-final',49,'count',10),('mesh-gap',549,'penetration',122)]:
 d=rows(k);failed=sum(float(r[f])>0 for r in d);print(k,len(d),failed);assert len(d)==N and failed==c
assert all(float(r['count'])==0 for r in rows('tools-final') if r['group'].startswith('early'))
assert len(rows('stop'))==360 and len(rows('impact'))==80
assert sum(r['bare_44V_screen']=='fails'for r in rows('EE49-head'))==192
assert len(rows('EE48-combined'))==1296
assert all(r['release']=='0'for k in ('S48-delta','mass','bearing','duty','EE49-head','closed','staging','stop')for r in rows(k))
print('QA completed')
