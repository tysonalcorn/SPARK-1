"""Optional offline CadQuery 2.7. Pass R54 root then extracted S53 studies/s53, G55 studies/g55 and EE55 hardware/electrical/ee55. No vehicle export."""
import hashlib
import csv,sys,zipfile,io
from pathlib import Path
import cadquery as cq
root=Path(sys.argv[1])/'studies/r54/native'
s=Path(sys.argv[2])
g=Path(sys.argv[3])/'results'
e=Path(sys.argv[4])
cq.Shape._bool_op.__defaults__=(False,)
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

file=g.parent/'basis/quad.zip'
assert hashlib.sha256(file.read_bytes()).hexdigest()=='33c9709d4ad647fdb75325114714c70881471e5a1c75f76d6c47c9afb033459f'
u=unpack(file)
boxes={k:box(q)for k,q in u.items()}
def install(A,add,drop,name):
 X={k:q for k,q in A.items()if k not in drop}
 assert set(drop)<=set(A) and set(add).isdisjoint(X)
 boxes.update({k:box(q)for k,q in add.items()})
 print(name,len(X)+len(add),end=' ')
 test(add,X)
 return X
print('S52-Q',len(u))
for tag in ('LF_','LB_','RF_','RB_'):
 a=boxes[tag+'face'];cx=(a[0]+a[3])/2;cz=(a[2]+a[5])/2
 d=[];eng=[]
 for i in range(5):
  x,y,z,X,Y,Z=boxes[tag+'motorbolt'+str(i)]
  d.append(round(((x+X-2*cx)**2+(z+Z-2*cz)**2)**.5,4))
  eng.append(round(max(Y-a[4],a[1]-y),4))
 print(tag,'PCD',d,'beyond outer face mm',eng)
p=unpack(s/'lid/rev/parts.zip')
A=install(u,p,['U_aft_S52','U52_button240','U52_button309','U52_keeper240','U52_keeper309'],'skin')
B=cq.Shape.importBrep(str(root/'base-batteries.brep')).Solids()
S={i['id']:B[int(i['solid_index'])]for i in tab(root/'order.csv')if i['id']in ('B49_M4_0_244.5','B49_M4_0_309')}
assert len(S)==2
A=install(A,S,[],'restore charged screws')
for k,q in S.items():
 x,y,z,X,Y,Z=box(q)
 print(k,'g',round(q.Volume()*.00785,6),'driver volume conflicts with and without skin mm3')
 for H in [2,5,10,56.3,57]:
  driver=cq.Solid.makeCylinder(3.5,H,((x+X)/2,(y+Y)/2,Z))
  print(H,check(driver,A)[1],check(driver,A,p)[1])
a=cq.importers.importStep(str(e/'plate55.step')).val().Solids()
r0=tab(e/'tables/plate55.csv')
assert all(abs(t.Volume()-float(i['volume']))<1e-3 for t,i in zip(a,r0,strict=True))
A=install(A,{'ee55_'+i['id']:t for t,i in zip(a,r0)},[i['id']for i in tab(e/'tables/remove55.csv')],'EE55')
SA=install(A,unpack(s/'out/module.zip'),[i['id']for i in tab(s/'out/retired.csv')],'S53 side only')
def mod(X,module,mass):
 q=cq.Shape.importBrep(str(g/(module+'.brep'))).Solids()
 n=tab(g/(module+'.csv'))
 assert all(abs(t.Volume()-float(i['mm3']))<1e-3 for t,i in zip(q,n,strict=True))
 return install(X,{i['id']:t for i,t in zip(n,q)},[i['id']for i in tab(g/(mass+'.csv'))if float(i['kg'])<0],module)
GA=mod(mod(A,'receiver','mass_change'),'rocker','rocker_mass')
for name,M in [('side',SA),('rear',GA)]:
 print(name,'width mm',round(max(boxes[k][4]for k in M)-min(boxes[k][1]for k in M),5))
 for tag in ('LF','LB','RF','RB'):
  sgn=1 if tag[0]=='L'else -1;x=176 if tag[1]=='F'else -202
  print(tag,'axial lead radius 5 from y149, 30/45/60 mm',*[check(cq.Solid.makeCylinder(5,l,(x,149*sgn,70),(0,-sgn,0)),M)[1][:4] for l in (30,45,60)])
  for radius in (43.5,44):
   cand,hit=check(cq.Solid.makeCylinder(radius,89,(x,60*sgn,70),(0,sgn,0)),M)
   print(tag,'plus 89 mm at radius',radius,'mm, collisions and total volume',len(hit),round(sum(v for _,v in hit),5),hit[:2])
for station in ('S53','bench'):
 blob=unpack(s/'out'/(station+'.zip'))
 print(station,len(blob),'missing battery cover screws',sorted(set(S)-set(blob)))
 for k in blob:
  boxes[k]=box(blob[k])
 assert set(S).isdisjoint(blob)
 T=install(blob,S,[],station+' recheck seats')
 for k,q in S.items():
  x,y,z,X,Y,Z=box(q)
  for H in [5,56.3,57]:
   d=cq.Solid.makeCylinder(3.5,H,((x+X)/2,(y+Y)/2,Z))
   print(k,H,check(d,T)[1],check(d,T,p)[1])
 del T,blob
print('Gauges only. Actual cable exit, fault containment and tolerances open.')



