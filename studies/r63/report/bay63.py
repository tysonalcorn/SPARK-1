# SPDX-License-Identifier: MIT
"""Read only. Reimport EE61 and challenge both the empty and occupied legacy drive vault."""
import csv,sys,io,zipfile,hashlib
from pathlib import Path
import cadquery as cq
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
def bb(s):
 b=Bnd_Box()
 BRepBndLib.AddOptimal_s(s.wrapped,b,False,False)
 return b.Get()
def near(u,v):
 return all(min(u[i+3],v[i+3])-max(u[i],v[i])>1e-5 for i in range(3))
def collisions(d,V,ex):
 ans=[]
 for k,s in d.items():
  b=bb(s)
  for p,(box,obj)in V.items():
   if p in ex or not near(box,b):continue
   hit=s.intersect(obj).Volume()
   if hit>1e-4:ans.append((k,p,hit))
 return ans
def brief(why,h):
 print(why,len(h),'positive pairs',round(sum(x[2] for x in h),2),'mm3 sum',','.join(sorted({p for k,p,m in h})[:10]))
def rows(p):return list(csv.DictReader((e/'tables'/(p+'.csv')).open()))
e=Path(sys.argv[1])
parts={}
for model in ['bay','grip','leads']:
 obj=cq.importers.importStep(str(e/(model+'.step'))).val().Solids()
 parts[model]={}
 for r,s in zip(rows(model),obj,strict=True):
  assert s.isValid() and max(abs(u-v)for u,v in zip(bb(s),map(float,r['bounds'].split())))<.001,(model,r['id'])
  parts[model][r['id']]=s
 print(model,len(obj),'valid STEP solids, listed extents within 0.001 mm')
for file,sha in zip(sys.argv[2:],['cca73ff0e59bb56234a05904a5ba4ad859da90dc95b5ecb2bb4480fb3da57775','92c4a1561600693c2ccecd4d2abf2256331628766967460470d4a255ca75a4cd'],strict=True):
 assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==sha
 with zipfile.ZipFile(file)as z:
  V={n:(bb(c),c)for n,c in zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True)}
 print(Path(file).name,len(V))
 h=collisions(parts['bay'],V,{'D_roof'})
 brief('installed replacing roof',h)
 brief('converter alone',[x for x in h if x[0]=='TEP5'])
 brief('air and terminal reserves',collisions(parts['leads'],V,{'D_roof'}))
 # 161 by 68 by 36, terminal location and brackets not modeled.
 m=cq.Solid.makeBox(161,36,68,(74.5,196.25,268))
 brief('RSD100C5 box same center no terminals',collisions({'case':m},V,set()))
 svc={r['id']:r['operation']for r in rows('service')}
 if len(V)!=2068:continue
 assert set(svc)<=set(V)
 tray={k:V[k][1]for k,r in svc.items()if r=='travel'}
 print(len(tray),'moving items. Removed from obstacles',len(svc)-len(tray))
 for drop,angles,dist in [(0,[0],(0,2,15,25,50,80,105,130,155,180,205,230,255,280,305,330,355)),(0,[-.35,.35],[0,80,150]),(1.25,[-.35,.35],[0,80,150,200]),(1.25,[-.45,.45],[0,80,150,200])]:
  bad=[]
  for a in angles:
   for d in dist:
    moved={k:(s.rotate((-16,-250,287.5),(0,-250,287.5),a) if a else s).translate((0,-d,drop))for k,s in tray.items()}
    h=collisions(moved,V,svc)
    if h:bad.append((a,d,len(h)))
  print('rise',drop,'angles',angles,'blocked of',len(angles)*len(dist),bad)
 gp=parts['grip']|{k:V[k][1]for k in ('U_feed161','U_feed177','U_load')}
 om={k for k,r in svc.items()if r=='cover'}|set(gp)|{'U_gate','U_lock149','U_lock189'}
 for offset in [-2,0,2]:
  print('offset',offset,'mm 0/8/16/24/26 withdrawal overlaps',[len(collisions({k:s.translate((offset,-d,0))for k,s in gp.items()},V,om))for d in [0,8,16,24,26]])

