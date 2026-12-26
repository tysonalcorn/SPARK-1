# SPDX-License-Identifier: MIT
"""C47. Split passage, separate captured collar. CAD study, no powered work."""
from pathlib import Path
import cadquery as cq,io,zipfile,math,sys,csv,hashlib,itertools
cq.Shape._bool_op.__defaults__=(False,)
def bb(s):
 b=s.BoundingBox();return tuple(getattr(b,k)for k in 'xmin ymin zmin xmax ymax zmax'.split())
def near(a,b,r=-1e-5):return all(a[i]<b[i+3]+r and b[i]<a[i+3]+r for i in range(3))
def volume(a,b):return sum(abs(q.Volume())for q in a.intersect(b).Solids())
def table(name,cols,rows):
 with open(name+'.csv','w',newline='')as f:
  wr=csv.writer(f);wr.writerow(cols.split());wr.writerows(rows)
def box(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def xc(x,X,y,z,r):return cq.Solid.makeCylinder(r,X-x,(x,y,z),(1,0,0))
def yc(y,Y,r):return cq.Solid.makeCylinder(r,Y-y,(-190,y,246),(0,1,0))
def hex(x,X,y,z,af):return cq.Workplane('YZ',origin=(x,y,z)).polygon(6,2*af/math.sqrt(3)).extrude(X-x).val()
def ins(x,X,y,z,sign):
 # Overmolded, keyed anti-pullout flange at loaded far face. Threads omitted.
 flange=x if sign<0 else X-2
 return xc(x,X,y,z,3.5).fuse(hex(flange,flange+2,y,z,8.5)).clean()
def cap(x,y,z,length,sign):
 a,b=sorted([x,x+sign*length]);c,d=sorted([x,x-sign*4]);e,f=sorted([x-sign*4.1,x-sign*2])
 return xc(a,b,y,z,2).fuse(xc(c,d,y,z,3.5)).cut(hex(e,f,y,z,3)).clean()
def load(p):
 with zipfile.ZipFile(p)as z:
  return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
source=Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='39d9d3356116165c514d094479863feeba2f49bf704c7cac340882d4992aaa5e'
D=load(source);assert len(D)==2077
print('input loaded',flush=True)
overlay={};mass=[];tools={}
# Plane X -190 divides the two shells. Z 246 is the straight cable centre.
for s,l in [(1,'L'),(-1,'R')]:
 def orient(q):return q if s==1 else q.mirror('XZ')
 def add(k,q,rho):
  k='C47_'+l+'_'+k
  q=orient(q)
  assert len(q.Solids())==1 and q.isValid(),k
  overlay[k]=q
  mass.append([k,'add',rho,q.Volume(),rho*q.Volume()*1e-3,*q.Center().toTuple()])
 def tool(k,t):tools[l+k]=orient(t)
 tray=D[l+'_tray']
 body=box(-212,151,224,-168,181,268).fuse(box(-180,177,224,-165,197,268)).clean()
 body=body.cut(yc(149,186,11),yc(154.5,165.5,19)).clean()
 # Narrow land at entry, solid rear flange. Remove polymer away from load paths.
 body=body.cut(box(-213,168,234,-207,182,258),box(-173,168,236,-164,199,256))
 # extend central web to join wall feet
 for i,z in enumerate((230,262)):
  for a,x,X,y,sign in [('wall',-176.5,-168.5,190,-1),('cap',-186,-178,175,1)]:
   f=ins(x,X,y,z,sign)
   add(a+'_insert'+str(i),f.cut(xc(x-1,X+1,y,z,2)),7.85)
   if a=='wall':
    tray=tray.cut(orient(xc(-167,-161,y,z,2.25)))
    b=cap(-162,y,z,16,sign)
    tool(a+str(i),xc(-158,-47,y,z,3))
    tool(a+'screw'+str(i),xc(-162,-133,y,z,3.5))
    body=body.cut(f,xc(-178.8,-164,y,z,2.25))
   else:
    b=cap(-212,y,z,35,sign)
    tool(a+str(i),xc(-344,-216,y,z,3))
    tool(a+'screw'+str(i),xc(-265,-212,y,z,3.5))
    body=body.cut(f,xc(-213,-176,y,z,2.25))
   add(a+'_M4_'+str(i),b,7.85)
 # Local 1 mm top scallop at cable crossing. Shield floats 1 mm higher in terminal reservation.
 tray=tray.cut(orient(xc(-166,-161,218,383.5,72.5))).clean()
 g=l+'guard';overlay[g]=D[g].translate((0,0,1))
 for u,sgn in [(D[g],-1),(overlay[g],1)]:
  mass.append([g,'relocate',1.27,sgn*u.Volume(),sgn*1.27*u.Volume()*1e-3,*u.Center().toTuple()])
 assert tray.isValid()and len(tray.Solids())==1
 k=l+'_tray';overlay[k]=tray
 cut=D[k].cut(tray)
 mass.append([k,'drill',2.70,-cut.Volume(),-cut.Volume()*.0027,*cut.Center().toTuple()])
 add('shoe',body.intersect(box(-190,150,220,-160,200,275)).clean(),1.27)
 add('lid',body.intersect(box(-220,150,220,-190,200,275)).clean(),1.27)
 add('ferrule',yc(157.5,162.5,15).cut(yc(155,165,7)),1.27)
delids={'Lgland','Rgland'}
A={k:v for k,v in D.items()if k not in delids}|overlay
table('mass','id action rho_g_cm3 mm3 delta_g x_mm y_mm z_mm',mass)
print('overlay',len(overlay),'assembly',len(A),'total g',sum(r[4]for r in mass),flush=True)
out=cq.Compound.makeCompound(list(overlay.values()));buf=io.BytesIO();out.exportBrep(buf)
with zipfile.ZipFile('overlay.zip','w') as z:
 for name,v in [('assembly.brep',buf.getvalue()),('order.txt',('\n'.join(overlay)+'\n').encode())]:
  z.writestr(zipfile.ZipInfo(name,(2026,1,1,0,0,0)),v,compress_type=8)
out.exportStep('overlay.step')
re=[]
for fmt,solids in [('STEP',cq.importers.importStep('overlay.step').val().Solids()),('BREP',list(load('overlay.zip').values()))]:
 for i,((k,q),v)in enumerate(zip(overlay.items(),solids,strict=True)):
  err=abs(q.Volume()-v.Volume())
  assert v.isValid()and err<.001 and math.dist(bb(q),bb(v))<.001
  re.append([fmt,i,k,v.Volume(),err,math.dist(bb(q),bb(v))])
table('readback','format ordinal id mm3 err_mm3 bounds_err_mm',re)
print('exports good',flush=True)
B={k:bb(t)for k,t in A.items()};assert len(B)==2097
rows=[]
def check(stage,k,v,skip=(),limit=None):
 b=bb(v);hits=[];n=0
 for j in sorted(A if limit is None else limit):
  if j in skip or not near(b,B[j]):continue
  n+=1;m=volume(v,A[j])
  if m>.0001:hits.append(j+'='+str(round(m,5)))
 rows.append([stage,k,n,len(hits),'|'.join(hits)])
 if hits:print(rows[-1],flush=True)
for k,q in overlay.items():check('seated',k,q,{k}|{j for j in overlay if j<k})
print('NB',sum(r[2]for r in rows),flush=True)
table('static','stage target neighbours collisions interference_mm3',rows)
rows=[]
for s,l in [(1,'L'),(-1,'R')]:
 tag='C47_'+l+'_'
 side={k for k in overlay if k.startswith(tag)}
 loom=l+'loom';ferrule=tag+'ferrule';mates=l+'mates'
 def mirror(a):return a if s==1 else a.mirror('XZ')
 panels={k for k in A if k.startswith('W9_'+l+'_')and k.endswith(('_sweep','_crown','_flash'))or k.startswith('P9_'+l+'_')and any(x+'1' in k for x in ('mid','nose','tail'))}
 for k,q in tools.items():
  if k[0]!=l:continue
  which='cap' if 'cap'in k else 'wall'
  omit={tag+which+'_M4_'+k[-1]}
  check('driver_late',k,q,omit)
  check('driver_early',k,q,omit|panels|{l+'a_1290',l+'f_1290',l+'guard'})
 check('rear_access',l,mirror(box(-388,87,228,-173,148,264)),{mates})
 check('axial_demate',l,mirror(box(-204,51,237,-176,94,255)),set())
 # Lid slides along the split after its two bolts have left.
 group={tag+'lid',tag+'cap_M4_0',tag+'cap_M4_1'}
 for d in [1,5,10,20,30,48,80,140]:
  check('lid_remove',l+str(d),A[tag+'lid'].translate((-d,0,0)),group|panels)
 # Conservative prism enclosing all C47 parts during 350 mm lateral travel.
 # Clearance applies only after removal of all three upper panels, stowed connector, tray supported externally.
 group=side|{l+'_tray',l+'a_1290',l+'f_1290',l+'guard',loom,mates}
 check('additions_tray_draw',l,mirror(box(-216,151,224,-158,547,268)),group|panels)
 # Relative panel motion. Prism covers every new part, tests full external draw by AABB separation.
 for k in sorted(panels):
  x,y,z,X,Y,Z=B[k]
  prism=box(x,min(y,y+350*s),z,X,max(Y,Y+350*s),Z)
  check('panel_prism',k,prism,(),side)
table('service','stage target neighbours collisions interference_mm3',rows)
print('service',len(rows),flush=True)
rows=[]
for s,l in [(1,'L'),(-1,'R')]:
 tag='C47_'+l+'_'
 loom=l+'loom';ferrule=tag+'ferrule';mates=l+'mates'
 # Full inherited Y-Z grid and eight independent XYZ extreme combinations per side.
 for u,v,w in [(0,y,z)for y in range(-2,3) for z in (-2,0,2)]+list(itertools.product((-2,2),repeat=3)):
  d=(u,s*v,w)
  for k in [loom,ferrule]:
   check('offset',k+str(d),A[k].translate(d),{loom,ferrule,mates})
  if u==0:
   m=volume(D[loom].translate(d),D[l+'gland'])
   rows.append(['original',loom+str(d),1,int(m>.0001),round(m,5)])
 # Show actual physical interference with groove shoulders 0.1 mm past geometric limit.
 for u,w in [(0,0),(-2,2),(2,-2)]:
  for v in [-3.1,3.1]:
   check('stop_witness',ferrule+str((u,v,w)),A[ferrule].translate((u,s*v,w)),(),[tag+'shoe',tag+'lid'])
table('offsets','stage target neighbours collisions interference_mm3',rows)
print('offsets',len(rows),flush=True)
