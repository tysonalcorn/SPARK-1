"""SPARK-1 S45 cable retrofit study. Read S44 joint.zip and G44 results. No release."""
from pathlib import Path
import cadquery as cq,zipfile,io,csv,sys,hashlib,math
cq.Shape._bool_op.__defaults__=(False,)
p=Path(sys.argv[1]);g=Path(sys.argv[2]);out=Path('result');out.mkdir(exist_ok=True)
z=zipfile.ZipFile(p)
D=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def bb(v):
 b=v.BoundingBox()
 return tuple(round(a,5)for a in [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def B(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def cyl(x,z,r,y,Y):return cq.Solid.makeCylinder(r,Y-y,(x,y,z),(0,1,0))
def shell(d):
 v=B(-224+d,-211+d,361+d,-12+d,-185.5+d,510-d)
 return v.fillet(59-d,[e for e in v.Edges() if e.Center().x<-223.99+d and abs(e.tangentAt().y)>.99])
def table(name,header,rows):
 with (out/name).open('w',newline='') as fp:
  w=csv.writer(fp);w.writerow(header.split());w.writerows(rows)
A={};rows=[]
def add(key,v,mat,dens,color):
 assert len(v.Solids())==1 and v.isValid(),key
 v=v.Solids()[0];A[key]=v
 rows.append((key,mat,round(v.Volume()*dens*.001,4),color,*bb(v)))
old=D.pop("1711-S25_perch");perch=old
cover=shell(0).cut(shell(2.4))
# Narrow recessed color lands, in the same skin.
for x,w in [(-184,54),(-122,7),(-108,7)]:
 recess=cq.Workplane('XZ',origin=(x,-210.4,436)).polyline([(0,-8),(w,-8),(w+6,8),(6,8)]).close().extrude(2).val()
 cover=cover.cut(recess)
stations=[(-56,417),(-56,445),(-24,417),(-24,445)]
for i,(x,h) in enumerate(stations):
 c=lambda r,y,Y:cyl(x,h,r,y,Y)
 perch=perch.cut(c(3.05,-187,-179))
 riv=c(3,-185,-176).fuse(c(4.5,-186,-185),c(4.5,-182,-180)).cut(c(2,-187,-175))
 add('S45_insert_'+str(i),riv,'steel',7.85,'steel')
 bolt=c(2,-205,-175).fuse(c(3.5,-209,-205)).cut(cq.Workplane('XZ',origin=(x,-206.5,h)).polygon(6,3/math.cos(math.pi/6)).extrude(4).val())
 add('S45_M4x30_'+str(i),bolt,'steel',7.85,'navy')
 cover=cover.fuse(c(6.5,-209,-186)).cut(c(2.4,-212,-184),c(4.25,-212,-205))
add('1711-S45_perch',perch,'Al-proxy',2.7,'navy')
add('S45_keel',cover,'PETG',1.27,'ivory')
table('added.csv','id material grams finish xmin ymin zmin xmax ymax zmax',rows)
table('removed.csv','id material grams',[('1711-S25_perch','polymer-proxy',round(old.Volume()*.0012,4))])
(out/'order.txt').write_text(''.join(k+'\n'for k in A))
(out/'removed.txt').write_text('1711-S25_perch\n')
cm=cq.Compound.makeCompound(list(A.values()))
if '--verify' not in sys.argv:
 cm.exportBrep(str(out/'assembly.brep'));cm.exportStep(str(out/'assembly.step'))
print('built',rows,flush=True)
for chk in [cq.Shape.importBrep(str(out/'assembly.brep')),cq.importers.importStep(str(out/'assembly.step')).val()]:
 for a,b in zip(A.values(),chk.Solids(),strict=True):assert max(abs(i-j) for i,j in zip(bb(a),bb(b)))<0.001 and b.isValid()
cache={k:bb(v) for k,v in (D|A).items()};checks=[]
def check(stage,t,V,Q):
 a=bb(V)
 for k,q in Q.items():
  b=cache.get(k) or bb(q)
  if not all(a[i+3]>=b[i]-0.0001 and b[i+3]>=a[i]-0.0001 for i in range(3)):continue
  vol=sum(abs(w.Volume()) for w in V.intersect(q).Solids())
  checks.append((stage,t,k,round(vol,6)))
  if vol>0.0001:print('HIT',checks[-1],flush=True)
E=D.copy()
for k,v in A.items():check('park',k,v,E);E[k]=v
print('park',len(checks),flush=True)
for i,(x,h) in enumerate(stations):
 Q={k:q for k,q in E.items() if k!='S45_M4x30_'+str(i)}
 check('driver',str(i),cyl(x,h,3.6,-500,-209),Q)
 check('head exit',str(i),cyl(x,h,3.5,-500,-205),Q)
 check('stem exit',str(i),cyl(x,h,2,-500,-175),Q)
Q={k:q for k,q in E.items()if not k.startswith(('S45_M4','S45_keel'))}
for d in [0.1,1,4,7,20,50,100,210]:
 check('cover withdrawal',str(d),cover.translate((0,-d,0)),Q)
table('checks.csv','case part against overlap_mm3',checks)
branches=[]
for n in sorted(list(g.glob('view_*.brep'))+list(g.glob('dock_*.brep'))+list(g.glob('revised_*.brep'))):
 V=cq.Shape.importBrep(str(n)).Solids();T=list(csv.DictReader(n.with_suffix('.csv').open()))
 assert len(V)==len(T),(n,len(V),len(T))
 beg=len(checks)
 for i,(v,r) in enumerate(zip(V,T)):check(n.stem,str(i)+' '+r['id'],v,A)
 branches.append((n.stem,len(V),len(V)*len(A),len(checks)-beg,sum(row[-1]>1e-4 for row in checks[beg:])))
table('branches.csv','pose bodies pairs boolean_pairs hits',branches)
table('centroids.csv','id signed_g x y z',[(k,r[2],*v.Center().toTuple()) for (k,v),r in zip(A.items(),rows)]+[('1711-S25_perch',-old.Volume()*.0012,*old.Center().toTuple())])
table('checks.csv','case part against overlap_mm3',checks)
from OCP.BRepAdaptor import BRepAdaptor_Surface
line=D['1705-S25_line'];print('radii', [BRepAdaptor_Surface(f.wrapped).Torus().MajorRadius() for f in line.Faces() if f.geomType()=='TORUS']);print('length',line.Volume()/math.pi/2.4**2,'hidden',line.intersect(B(-300,-400,300,-12,-100,600)).Volume()/math.pi/2.4**2,'distance',cover.distance(line),'added',sum(r[2] for r in rows)-old.Volume()*.0012,'checks',len(checks))
