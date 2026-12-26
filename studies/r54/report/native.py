"""R54 standalone, readable native Open CASCADE assemblies. Digital inspection only."""
import csv,hashlib,io,zipfile
from pathlib import Path
import cadquery as cq
from collections import defaultdict, Counter
p=Path('../S49F/studies/s49');q=Path('../candidate/payload/studies/r54/native')
q.mkdir(parents=True,exist_ok=True)
def rd(k):return list(csv.DictReader((p/'out'/(k+'.csv')).open()))
def digest(b):return hashlib.sha256(b).hexdigest()
f=p/'out/S49F.zip'
print('source archive',digest(f.read_bytes()))
with zipfile.ZipFile(f)as z:
 ids=z.read('order.txt').decode().splitlines()
 cad=z.read('assembly.brep')
 print('BREP',len(cad),digest(cad))
 O=dict(zip(ids,cq.Shape.importBrep(io.BytesIO(cad)).Solids(),strict=True))
M={r['id']:r['module']for r in rd('installed')}
G={'D24_exclusion','S25_dummy'}
assert set(O)==set(M)|G
fields={r['id']:r for r in rd('ledger') if r['off_model']=='False'}
print(len(O),len(M),Counter(M.values()))
groups=defaultdict(list)
for k in O:
 n=M.get(k,'analysis-only');data=fields[k]
 if n=='frame-base':
  if data['family']=='Structural frame':n='base-structure'
  elif data['family']in ['Battery carriers and structure','Two B30 battery references']:n='base-batteries'
  else:n='base-equipment'
 if n=='frame-body':
  if data['family']=='Structural frame':n='body-structure'
  elif data['family'].startswith('Arm'):n='body-arm'
  else:n='body-equipment'
 if n=='frame-head':
  if k.startswith(('H9_GV_','H9_IR_','H9_opticV_','H9_Halo_')):n='head-optics'
  elif k.startswith('H9_'):n='head-equipment'
  else:n='head-mounts'
 groups[n].append(k)
def bounds(a):
 b=a.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def convert(ks):
 s=cq.Compound.makeCompound([O[k]for k in ks])
 b=io.BytesIO();s.exportBrep(b)
 return b.getvalue()
parts=[];lines={}
def record(n,ks):
 b=convert(ks)
 print(n,len(b),len(ks),flush=True)
 if len(b)>=4400000:
  print('FAMILIES',n,Counter(fields[k]['family'] for k in ks))
  return
 assert b.isascii() and b'\x00'not in b
 file=n+'.brep'
 (q/file).write_bytes(b)
 T=cq.Shape.importBrep(io.BytesIO(b)).Solids()
 worst=[0.,0.]
 for j,(k,t)in enumerate(zip(ks,T,strict=True)):
  e=max(abs(v-u)for v,u in zip(bounds(O[k]),bounds(t)))
  r=abs(t.Volume()-O[k].Volume())/max(1,abs(O[k].Volume()))
  assert t.isValid() and e<1e-5 and r<1e-6,(k,e,r)
  worst=[max(worst[0],e),max(worst[1],r)]
  assert k not in lines
  lines[k]=[ids.index(k),k,M.get(k,'analysis-only'),file,j,int(k not in G),0]
 parts.append([file,len(b),digest(b),len(ks),*worst,0])
for n,ks in groups.items():record(n,ks)
assert len(lines)==len(O)
for n,h,rows in [('parts','file bytes sha256 solids worst_bounds_mm worst_volume_relative release',parts),('order','source_index id group file solid_index visible release',sorted(lines.values()))]:
 with open(q/(n+'.csv'),'w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(h.split());w.writerows(rows)
print('valid shape and identity',len(lines),len(parts))
