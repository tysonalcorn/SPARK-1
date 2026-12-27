"""Independent native S56 host / EE60 STEP gauge spot checks. CAD only."""
import csv,hashlib,io,sys,zipfile
from pathlib import Path
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
host,ee=map(Path,sys.argv[1:])
def tab(t):
 with (ee/'tables'/(t+'.csv')).open() as f:return list(csv.DictReader(f))
def read_step(t):
 parts=cq.importers.importStep(str(ee/(t+'.step'))).val().Solids()
 rec=dict(zip((v['id'] for v in tab(t)),parts,strict=True))
 assert all(s.isValid() for s in parts)
 return rec
def body(t,sha):
 p=host/(t+'.zip'); assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
 with zipfile.ZipFile(p) as z:
  return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def box(x,y,z,l,w,h):return cq.Solid.makeBox(l,w,h,cq.Vector(x,y,z))
def overlap(a,b):
 return min(a.xmax-b.xmin,b.xmax-a.xmin,a.ymax-b.ymin,b.ymax-a.ymin,a.zmax-b.zmin,b.zmax-a.zmin)>1.e-5
def common(parts,to):
 bs=[(n,b,b.BoundingBox())for n,b in to.items()]
 d={}
 for k,a in parts.items():
  ab=a.BoundingBox()
  for n,b,bb in bs:
   if not overlap(ab,bb):continue
   v=sum(abs(x.Volume()) for x in a.intersect(b).Solids())
   if v>.0001:d[k,n]=round(v,4)
 return d
ins=read_step('insert60')
for label,key,sha,shell in [('D200','mapping','071c68b000ad5007bd8e11a5474ba58ba9ea51b4bf968ab63e484d0f6fe22cf3','vent60'),('M56','OEM_action','0552898658ef4fa5175ab374f69cb5e093f478a2cd32c8ab5ced1724f12395f9','OEMvent60')]:
 orig=body(label,sha)
 keep=[r['id'] for r in tab(key) if r.get('retained_in_new',r.get('action')) in ['1','keep']]
 rest={k:orig[k] for k in keep}
 print(label,len(orig),len(rest))
 if label=='D200':
  tu=common({'TU':box(-138,-295,219,330,80,230)},rest|{k:orig[k] for k in ('D_aft_lid','D_fore_lid','tower_aft_lid','tower_fore_lid')})
  assert len(tu)==19
  print('second TU conflicts',len(tu))
 rest.update(read_step(shell))
 updated={k:v.translate((0,0,27 if label=='M56' else 0)) for k,v in ins.items()}
 found=common(updated,rest)
 print('insert pairs',len(found),'volumes mm3',sorted(found.values()))
 if label=='M56':
  assert sum(v for (k,n),v in found.items() if k=='V_top_space')==52576
  assert len(found)==6
  continue
 assert not found
 # Sweep the whole solid in X inside the otherwise unchanged structure.
 # Service volumes are absent, flexible harnesses and incidental friction are not keepers.
 wall={k:v for k,v in updated.items() if k not in ('VARTA','V_vent_aft','V_vent_fore','V_top_space')}
 for x in [-20,20]:
  obs=common({'pack':box(-135+min(0,x),181,216,330+abs(x),80,230)},rest|wall)
  print('X sweep',x,'mm solids',sorted(obs))
 print('Y at nominal pack edges, signed X-stop engagement in Y (mm)')
 p=ins['VARTA'].BoundingBox()
 print(sorted((k,round(min(p.ymax,s.BoundingBox().ymax)-max(p.ymin,s.BoundingBox().ymin),3))for k,s in ins.items() if k.startswith('V_side')))
 print('rise to overhead stop mm',round(ins['V_upper_stop155'].BoundingBox().zmin-p.zmax,3))
