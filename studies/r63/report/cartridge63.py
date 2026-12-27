# SPDX-License-Identifier: MIT
"""S58-R only. Native replay. Rigid removal hypotheses, no assembly procedure."""
from pathlib import Path
import cadquery as cq
import hashlib,io,csv,sys,zipfile
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
p=Path(sys.argv[1])
def bounds(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s.wrapped,b,False,False);return b.Get()
z=p/'S58-R.zip'
print(z.name,hashlib.sha256(z.read_bytes()).hexdigest())
with zipfile.ZipFile(z)as f:
 allparts=dict(zip(f.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids(),strict=True))
d={r['id']:r for r in csv.DictReader((p/'lower.csv').open())}
V={k:bounds(s) for k,s in allparts.items()}
M={r['id']:r for r in csv.DictReader((p/'master.csv').open())}
assert M.keys()==allparts.keys()
for n in d:
 r=M[n]
 diff=max(abs(float(r[j])-t)for j,t in zip('xyzXYZ',V[n]))
 assert diff<.001 and allparts[n].isValid(),(n,diff)
print(len(allparts),'installed, lower checked',len(d))
def hit(a,exclude):
 out=set()
 for k,s in a.items():
  v=bounds(s)
  for i,u in V.items():
   if i in exclude or any(min(u[j+3],v[j+3])-max(u[j],v[j])<1.e-5 for j in range(3)):continue
   if s.intersect(allparts[i]).Volume()>1e-4:out.add(i)
 return out
def run(group,fixed,down):
 mass=sum(float(d[k]['kg'])for k in group)
 blocked=[];what=set()
 for w in down:
  o=hit({k:allparts[k].translate((0,0,-w))for k in group},fixed|group)
  if o:blocked.append(w);what|=o
 print('count',len(group),'kg',round(mass,4),'blocked',blocked,'/',len(down),sorted(what)[:12])
for side in ['RF','LF','RB','LB']:
 members={k for k in d if k.startswith(side+'_')}
 move={k for k in members if '_tube' not in k and '_mount' not in k}
 # Assume complete removal of M6 fasteners and cradle support, tubes still in rail.
 locks={k for k in members if '_mount'in k}
 print(side,'down')
 sy=1 if side[0]=='L'else -1
 tire=side+'_tire'
 blockers=set()
 for a in [3,9,14,20,25,31,38,43,50,60,68,75,82,90,98,105]:
  blockers|=hit({tire:allparts[tire].translate((0,sy*a,0))},{tire,side+'_keeper',side+'_retainer'})
 print('16 axial wheel stations with washer and retainer absent. Obstructions',len(blockers),sorted(blockers))
 
 run(move,locks,[.5,2,5,10,25,40,65,90,110,155,170])
 # Simplified rear approach for a 5 mm socket screw, 8 mm shaft, air only. Actual head side unknown.
 x=176 if side[1]=='F'else -198
 sy=1 if side[0]=='L'else -1
 for length in [6,25]:
  failed=[]
  for i in [-1,1]:
   for j in [-1,1]:
    o=hit({'access':cq.Solid.makeCylinder(4,length,(x+23.57*i,8.9*sy,75+23.57*j),(0,-sy,0))},set())
    if o:failed.append(sorted(o))
  print('axial access projected',length,'blocked',len(failed),'/4',failed[:1])
car={k for k in d if k.startswith(('D58_', 'strap','Pclip','railP'))}
print('drive tray dropping with both railP after nuts and halo ties removed')
run(car,{k for k in d if k.startswith(('hbolt','hnut'))},[.5,2,5,10,25,40,65,90,110,155,170])

# Keep hangers, avoid relying on loose spacers being suspended. 2-D offset tests against the four bolt solids.
p0=(-11.5,0,57);p1=(-11.5,0,58)
arms={k for k in allparts if k.startswith('hbolt')}
tubes={k for k in allparts if k.startswith('lift') and not k.startswith('liftsleeve')}
for case in [car,car|tubes]:
 print('rods retained, traveling parts',len(case),'kg',round(sum(float(d[k]['kg'])for k in case),4))
 for dX,ang in [(0.,0.),(.34,0),(.36,0),(.41,0),(0,.10),(0,.125),(0,.14)]:
  bodies={k:allparts[k].rotate(p0,p1,ang).translate((dX,0,-1))for k in case}
  hits=hit(bodies,set(V)-arms)
  print('1 mm down, shift',dX,'yaw',ang,'hangers struck',len(hits))
# Compare the envelope of a keyed production bore at its stated nominal radial depth with fitted keys.
for o in ('LF','LB','RF','RB'):
 k=allparts[o+'_key'];v=V[o+'_key'];r=V[o+'_tire'];zc=(r[2]+r[5])/2
 top=zc-25/2+28.3
 m=cq.Solid.makeBox(v[3]-v[0]+2,v[4]-v[1]+2,10,(v[0]-1,v[1]-1,top))
 print(o,'nominal key exceeds bore roof by',round(v[5]-top,4),'mm. Through-rectangle excess',round(k.intersect(m).Volume(),4),'mm3')
print('Positive-volume threshold 0.0001 mm3. No floor, connector, handling, dynamic load or tool credit.')
