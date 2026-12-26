"""Independent low bay STEP service check with CadQuery 2.7."""
import csv,math,cadquery as cq,tempfile,hashlib,io,zipfile,sys
from pathlib import Path
from functools import lru_cache
cq.Shape._bool_op.__defaults__=(False,)
p=Path('inputs/SPARK-1-S44-review.zip')
if p.exists():
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='5b68234932cc2e390193e97f962005e94a8d71c871726e8f0b0200230c398dc6'
 archive=zipfile.ZipFile(p)
 def get(n):return archive.read('studies/s44/'+n)
 print('S44 exact ZIP verified')
def getcsv(n):return list(csv.DictReader(io.StringIO(get('results/'+n+'.csv').decode())))
def load(n):
 f=zipfile.ZipFile(io.BytesIO(get('results/'+n+'.zip')))
 names=f.read('order.txt').decode().splitlines()
 if 'assembly.brep' in f.namelist():s=cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids()
 assert len(s)==len(names)==len(set(names))
 return dict(zip(names,s))
@lru_cache(None)
def B(v):
 b=v.BoundingBox()
 return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def V(u,v):
 a,b=B(u),B(v)
 if any(min(a[i+3],b[i+3])-max(a[i],b[i])<1e-6 for i in range(3)):return 0.
 return sum(abs(s.Volume())for s in u.intersect(v).Solids())
def hits(test,obs):return [(k,j,round(v,5))for k,x in test.items()for j,y in obs.items()if k!=j and (v:=V(x,y))>1e-5]
z=zipfile.ZipFile('inputs/SPARK-1-EE45-review.zip')
assert hashlib.sha256(Path(z.filename).read_bytes()).hexdigest()=='535e6a62d65419dc3532c05a359675b60748874f2689ae38bfd697bd54362073'
def read(n):return z.read('hardware/electrical/ee45/results/joint/'+n)
data={r['item']:r for r in csv.DictReader(io.StringIO(read('new-parts.csv').decode()))}
with tempfile.TemporaryDirectory(dir='sleeve')as d:
 p=Path(d)/'g.step';p.write_bytes(read('service.step'))
 A=dict(zip(data,cq.importers.importStep(str(p)).val().Solids(),strict=True))
assert len(A)==16 and all(v.isValid() and max(abs(a-b) for a,b in zip(B(v),map(float,data[k]['size'].split())))<.001 for k,v in A.items())
D=load('joint')
meta={r['id']:r for r in getcsv('added')}
lot=lambda k:meta.get(k,{}).get('lot')
F={k:v for k,v in D.items()if lot(k) not in ('cover','keeper','protected volume','cassette')}
H={k:v for k,v in D.items()if lot(k)=='keeper'}
C={k:v for k,v in D.items()if lot(k)=='cover'}
M={k:v for k,v in D.items()if lot(k)=='cassette' and k not in ('B60_volume','side_liner_-1','side_liner_1')}|A
assert (len(F),len(H),len(C),len(M))==(1916,10,10,38)
S=F|H|C|M
print('Joint S44+L22, EE45, assembled, seated hits',len(D),len(A),len(S),hits(A,S))
sweep={}
for k,v in M.items():
 x,y,z0,X,Y,Z=B(v)
 if k.startswith('cheek'):
  f,=[t for t in v.Faces()if abs(B(t)[0]-X)<1e-6 and abs(B(t)[3]-X)<1e-6]
  assert abs(f.Area()*(X-x)-v.Volume())<.001
  sweep[k]=cq.Solid.extrudeLinear(f.outerWire(),f.innerWires(),(500+X-x,0,0)).translate((x-X,0,0))
 else:sweep[k]=cq.Solid.makeBox(500+X-x,Y-y,Z-z0,(x,y,z0))
print('500mm screen pairs / hits',len(sweep)*len(F),hits(sweep,F))
m={k:float(data[k]['grams']if k in A else meta[k]['g'])/1000 for k in M}
mass=sum(m.values())
cg=sum(v.Center().x*m[k]for k,v in M.items())/mass
print('Moving kg, CG X, neutral travel, one rail moment at 44/49mm Nm',mass,cg,210-cg,*[mass*9.80665*y for y in (.044,.049)])
for angle,yp in [(0.65,0),(-.65,0),(.01,0),(.25,-76),(.32,-76),(.35,-76),(.4,-76),(.45,-76),(.5,-76)]:
 print('Angle, pivot Y, hits',angle,yp,hits({k:v.rotate((0,yp,241),(1,yp,241),angle).translate((30,0,0))for k,v in M.items()},F))
for k,v in A.items():
 if k.startswith('M3_'):
  probe=cq.Solid.makeCylinder(5,150,(210.5,v.Center().y,v.Center().z),(1,0,0))
  print(k,'tool covered, open',hits({'probe':probe},C),hits({'probe':probe},F|H|M))
for dx,dy in [(0,1.01),(1.01,0),(1.51,0)]:
 print('Bare case shifts X Y vs keeper and moving pack surround',dx,dy,hits({'case':A['case'].translate((dx,dy,0))},M|H))
for width in [121.3,198]:
 g=cq.Solid.makeBox(26,width,43,(230,-width/2,302))
 print('SB50 total work width, uncovered clashes, covered clashes',width,hits({'SB50_protection':g},M|H|F),hits({'SB50_protection':g},C))
# Lug, stop and M3 groups translate as a pair of attached assemblies. Positive attachment to cheeks unspecified.
blocks={k:v for k,v in A.items()if k.startswith(('stop_','lug_','M3_'))}
for dx in [1,12,40]:
 print('Blocks moving relative to cheeks after keeper removal mm',dx,hits({k:v.translate((dx,0,0))for k,v in blocks.items()},F|{k:v for k,v in M.items()if k not in blocks}))
W=2*9.80665*11.1;L=178.5
print('Single beam 2g MPa, deflection mm, nominal lug transfer N each',1.5*W*L/(12*7**2),W*(L/7)**3/(4*69000*12),W/2)
print('Inert geometry study only. No service, isolation, powered or release credit.')

