"""Independent S47 study. Run from report with S47 and EE48 extractions."""
import io,math,hashlib,zipfile,csv
from pathlib import Path
from neck import c,bb,section,vol
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
p=Path('../S47/studies/s47/results')
e=Path('../EE48/hardware/electrical/ee48')
digest=lambda t:hashlib.sha256(t).hexdigest()
def read(n):
 with (p/(n+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def cad(n):
 with zipfile.ZipFile(p/(n+'.zip'))as z:
  ks=z.read('order.txt').decode().splitlines()
  return dict(zip(ks,c.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def shells(v):
 dims=[]
 for f in v.Faces():
  ad=BRepAdaptor_Surface(f.wrapped)
  if ad.GetType()!=GeomAbs_Cylinder:continue
  cf=ad.Cylinder();x,y,z=cf.Location().Coord()
  if abs(cf.Axis().Direction().Y())>.999 and math.hypot(x-25.2,z-42)<.02:
   b=bb(f);dims.append(tuple(round(t,4)for t in (b[1],b[4],cf.Radius())))
 return sorted(dims)
def axis():
 narrow=cad('S47-recovery')
 print('bridge recovery occurrence count',len(narrow))
 for k in ['wall','C47_spreader','C47_cap','backup_stub','backup_HTH','backup_keeper','backup_inboard','backup_end']:
  print(k,'Y start, end, radius',shells(narrow['L'+k]))
 for side,dir in [('L',1),('R',-1)]:
  stub,wall,cap,bolt,spreader=[narrow[side+k]for k in ['backup_stub','wall','C47_cap','backup_inboard','C47_spreader']]
  def move(s,x=0,y=0):return s.translate((x,dir*y,0))
  print(side,'axial shift common mm3 to cap/spreader',[(x,round(vol(move(stub,y=x),cap),4),round(vol(move(bolt,y=x),spreader),4))for x in [0,.1,.69,.71]])
  for delta in [.10,.15,.16,.50,.51,.65,.66]:
   q=move(stub,x=delta)
   print(side,'radial mm / hits mm3 wall cap',delta,round(vol(q,wall),4),round(vol(q,cap),4))
  print(side,'cap over shaft, bare vs fitted roller',[(dy,round(vol(move(cap,y=dy),stub),4),round(vol(move(cap,y=dy),narrow[side+'backup_HTH']),4))for dy in [0,25,65,100,125]])
def breakout():
 b=e/'EE48-exit.step'
 assert digest(b.read_bytes())=='98b44efe8eea19c463685d966496e86e8b38fc18cfbd3e8b3bb67ea948a533bd'
 lead,deck,skin=c.importers.importStep(str(b)).val().Solids()[-3:]
 trial=cad('S47-wide-D52')
 print('D52 model count',len(trial),'BB of lead',bb(lead))
 # Face opening assessment in the actual final trial.
 print('lead parked into original substitution',section(lead,trial))
 assert 'D0deck' in trial
 print('deck volume correction for comparison',deck.Volume()-trial['D0deck'].Volume())
 for n,q in [('D0deck',deck),('Dfore_cover',skin)]:
  print('substitution',n,'old and new bbox',bb(trial[n]),bb(q),'volume difference',q.Volume()-trial[n].Volume())
 print('modified deck, original front service skin',section(lead,trial|{'D0deck':deck}))
 for j in (0,1,5,12,20,30,45,60,80,140,200):
  print('panel shift, stub overlap',j,round(vol(trial['Dfore_cover'].translate((0,j,0)),lead),5))
 # A 2 mm increase to the service tool or boot envelope need not preserve nominal fit.
 for pad in (0,1,2):
  pull=c.Solid.makeBox(40+2*pad,192,34+2*pad,(196-pad,297,263-pad))
  obs={k:s for k,s in trial.items()if not k.startswith(('Dlid_','Dbeam_screw','Daft_cover','Dfore_cover','Dface_bar'))}
  print('tool padding',pad,section(pull,obs))
if __name__=='__main__':
 for n in ('S47','S47-narrow'):
  assert (p/(n+'.zip')).read_bytes()==Path('../L26/f-'+n+'.zip').read_bytes()
 axis()
 breakout()

