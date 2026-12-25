"""Read-only EE34 and S34 joined interface tests. No actuation or release."""
import math,hashlib,zipfile,io,csv,collections
from pathlib import Path
import cadquery as cq
import numpy as np
from OCP.BRepIntCurveSurface import BRepIntCurveSurface_Inter
from OCP.gp import gp_Pnt,gp_Lin,gp_Dir
Q=Path(__file__).resolve().parent
A=Q.parents[1]
if not __debug__:raise RuntimeError("Assertions required")
h=A/'hardware/head/h48'
l=h/'l9'
sha=lambda b:hashlib.sha256(b).hexdigest()
def rows(p):
 with p.open()as f:return list(csv.DictReader(f))
def read(f,k,csvfile):
 with zipfile.ZipFile(f)as z:
  ss=cq.Shape.importBrep(io.BytesIO(z.read(k+'.brep'))).Solids()
  return {r['id']:s for r,s in zip(rows(csvfile),ss,strict=True)}
base=read(A/'cad/assembly.zip','assembly',A/'cad/parts.csv')
def bb(s):
 b=s.BoundingBox();return np.array((b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax))
def volume(a,b):return sum(abs(c.Volume())for c in a.intersect(b).Solids())
import sys
q=A/'studies/s33/results'
g=A/'studies/g35/results'
sys.path.insert(0,str(g.parent))
import bay
S=read(q/'Frame.zip','Frame',q/'parts.csv')
assert sha((q/'Frame.zip').read_bytes())=='7a97346eeb1e2eb3e9ab9de279bc75ae19d8efa6a1f16b696847984e5729b3d3'
assert sha((g/'cassette.zip').read_bytes())=='82694fde8993149f7defb7ff278d94758b27e00ad4fade7dbed8ae5bccdba7ed'
with zipfile.ZipFile(g/'cassette.zip')as z:
 def scene(name):
  pieces=cq.Shape.importBrep(io.BytesIO(z.read(name+'.brep'))).Solids()
  return {t['id']:v for t,v in zip([r for r in rows(g/'cassette.csv')if r['view']==name],pieces,strict=True)}
 seat,pin,trans=map(scene,['seated','pinned','transferred'])
print('G35',len(seat),len(pin),len(trans))
gone={r['id']for r in rows(A/'cad/parts.csv')if bay.removed(r)}
S2={k:v for k,v in S.items()if k!='A60_case'and not(k.startswith('trim_')and k[5:]in seat)}
U=S2|seat

S34=Q
assert sha((S34/'results/seated.csv').read_bytes())=='cb52216547493962cdd167ed036aafe845d6d0e0689cded4651f8621ee2eff9e'
assert sha((S34/'results/cross.csv').read_bytes())=='6087862d3887d2f833d2cb01ded09ee080ef1f9c53ff7ecf31f1c42a7d018ba9'
H=h/'l10/design'
sense=read(H/'L10.zip','parts',H/'change.csv')
old={r['replaces']for r in rows(H/'change.csv') if r['replaces']}
a={n:s for n,s in base.items()if n not in gone|old}|U|sense
cam={'IO14_S_camheadL','IO14_S_camheadR'}
b={n:s for n,s in a.items()if n not in cam}
reg={r['id']:r for r in rows(S34/'results/seated.csv')}
assert len(a)==2068 and len(b)==len(reg)==2066 and set(reg)==set(b)
B={k:bb(v)for k,v in a.items()}
assert max(np.abs(B[k]-np.fromstring(reg[k]['bounds'],sep=' ')).max()for k in b)<.000051
print('Registered BREP positions',len(b),'Obsolete camera screws excluded',sorted(cam))

def hits(key,shape,pool,precomputed):
 box=bb(shape)
 possible=[k for k in pool if np.max(np.maximum(box[:3]-precomputed[k][3:],precomputed[k][:3]-box[3:]))<-.00001]
 return len(possible),[(k,round(vol,6))for k in possible if (vol:=volume(shape,pool[k]))>1e-5]
patches=seat|sense
checkcount=0;candidates=0;clashes=[];pool=b.copy()
for name,obj in patches.items():
 del pool[name]
 n,hits_i=hits(name,obj,pool,B)
 checkcount+=len(pool);candidates+=n
 clashes.extend((name,*item)for item in hits_i)
print('Seated all pairs, positive bbox, common volume',checkcount,candidates,len(clashes),clashes[:5])
assert not clashes and candidates==488
for k in sorted(cam):
 near=[(round(a[k].distance(v),5),n)for n,v in b.items()if np.linalg.norm(np.maximum(np.maximum(B[k][:3]-B[n][3:],B[n][:3]-B[k][3:]),0))<12]
 print(k,'nearest features',sorted(near)[:3])
delgate={'gate_L','gate_R','gatebolt_L','gatebolt_R','stop_front_1','stop_front_-1'}
leaf=set(seat)-set(pin)
moving=set(trans)-{'support'}
pinned={n:s for n,s in b.items()if n not in leaf}|pin
B.update({k:bb(v)for k,v in pin.items()})
active={k:v for k,v in pinned.items()if k not in delgate|moving}
assert len(active)==2021
def slab(x,X,y,Y,z,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def tube(x,X,y,r):return cq.Solid.makeCylinder(r,X-x,(x,y,233.5),(1,0,0))
def draw(q,extra=0,dx=405):
 x,y,z,X,Y,Z=bb(q)
 return slab(x,X+dx,y-extra,Y+extra,z-extra,Z+extra)
n=0;clashes=[]
for k in moving:
 m,j=hits(k,draw(pin[k]),active,B)
 n+=m;clashes.extend(j)
print('Before and after removing obsolete screws, volume tests and clashes',(len(active)+2)*len(moving),len(active)*len(moving),n,clashes)
assert n==80 and not clashes

# Nominal seated holes versus envelope of a rigid gate moving only along X.
for side,j in [('L',1),('R',-1)]:
 y=60*j;k='gate_'+side;u='runner_'+side;st='stop_front_'+str(j)
 untouched={n:x for n,x in pinned.items() if n not in {k,st,'gatebolt_'+side}}
 print('gate bound',side,hits(k,slab(135,304,y-12,y+12,228,282),untouched,B))
 # The gate starts x132 (pilots), main x136, upper x139, pad x135 at z250.
 parts=[slab(136,304,y-12,y+12,228,245),slab(139,304,y-12,y+12,244,282),draw(seat[st],dx=161)]
 parts += [tube(132,298,y+t,2.2) for t in (-8,8)]
 lost=seat[k]
 for p in parts:lost=lost.cut(p)
 print('uncovered gate mm3',sum(abs(t.Volume())for t in lost.Solids()),'swept contacts', [hits(k,p,untouched,B)[1] for p in parts])
 shaft=tube(121.5,304,y,2.5);head=tube(137.5,304,y,4.25)
 print('bolt clearance nominal',hits(k,shaft,untouched|{k:seat[k]},B),hits(k,head,untouched|{k:seat[k]},B))
 for dy in (0,.079,.081,.10):
  overlap=volume(seat[k].translate((0,dy,0)),seat[u])
  assert (overlap>1e-6)==(dy>.080)
  print('pilot bias',side,dy,'hits runner mm3',overlap)
for i in ('face_1','face_-1'):
 for p in (6,10,15):
  v=draw(pin[i],extra=p,dx=325-B[i][3])
  print('connector',i,p,hits(i,v,{k:s for k,s in pinned.items()if k not in ('face_1','face_-1','lead_1','lead_-1')},B))
for dy in (0,.2):
 for yaw in [0,.2,.25,.3]:
  jig=pin['floor'].translate((75,dy,0)).rotate((232,dy,0),(232,dy,1),yaw)
  print('floor X75 dy yaw',dy,yaw,hits('floor',jig,active,B))
