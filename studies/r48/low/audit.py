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
else:
 def get(n):return (Path(sys.argv[1])/n).read_bytes()
 print('directory only')
for row in Path('low/SOURCES.sha256').read_text().splitlines():
 h,n=row.split()
 assert hashlib.sha256(get(n)).hexdigest()==h
def getcsv(n):return list(csv.DictReader(io.StringIO(get('results/'+n+'.csv').decode())))
def load(n):
 f=zipfile.ZipFile(io.BytesIO(get('results/'+n+'.zip')))
 names=f.read('order.txt').decode().splitlines()
 if 'assembly.brep' in f.namelist():s=cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids()
 else:
  with tempfile.TemporaryDirectory(dir='low')as d:
   path=Path(d)/'g.step';path.write_bytes(f.read(n+'.step'))
   s=cq.importers.importStep(str(path)).val().Solids()
   assert all(v.isValid()for v in s)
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
A=load('N40-alternate')
M={k:v for k,v in A.items()if not k.startswith(('keeper','N40_button','shoe'))}
R={k:v for k,v in A.items()if k.startswith('shoe')}
added={r['id']:r for r in getcsv('added')}
old,new=({r['id']:float(r['kg'])for r in getcsv('N40-crosswalk')if r['action']==action}for action in ('remove','add'))
assert (len(A),len(M),len(R),len(old),len(new))==(44,32,2,23,27)
wt={k:new[k] if k in new else float(added[k]['g'])/1000 for k in M}
m=sum(wt.values())
cx,cy,cz=[sum(wt[k]*v.Center().toTuple()[i]for k,v in M.items())/m for i in range(3)]
print('Exchange 23 out 27 in kg',sum(old.values()),sum(new.values()))
print('Moving kg and mm CG',m,cx,cy,cz)
sweep={}
for k,v in M.items():
 x,y,z,X,Y,Z=B(v)
 f,=[face for face in v.Faces()if abs(B(face)[0]-X)<1e-6 and abs(B(face)[3]-X)<1e-6]
 assert abs(f.Area()*(X-x)-v.Volume())<.001
 sweep[k]=cq.Solid.extrudeLinear(f.outerWire(),f.innerWires(),(500+X-x,0,0)).translate((x-X,0,0))
print('Continuous sweep vs receivers',hits(sweep,R))
floor=M['cassette_floor']
for k,q in R.items():
 low=min(v.X for v in q.Vertices()if abs(v.Z-241)<1e-6)
 print(k,'shoe start, flat start, effective overlap travel',B(q)[0],low,low-B(floor)[3])
 for dz in [-.10,0,.10]:
  a,b=floor.translate((500,0,0)),q.translate((0,0,dz))
  print('Error mm, end overlap mm3, distance mm',dz,V(a,b),a.distance(b))
print('Lost-side moment Nm',min(abs(B(q)[i])for q in R.values()for i in [1,4])*m*9.80665/1000)
beam={k:v for k,v in M.items()if 'beam'in k}
for k,v in beam.items():
 t,L,h=[B(v)[i+3]-B(v)[i]for i in range(3)]
 print(k,'thickness, length, height mm',t,L,h)
 for g in (1,3):
  W=9.80665*new['N40_case']*g
  print(g,'g, MPa, mm',1.5*W*L/(h*t**2),W*(L/t)**3/(4*69000*h))
for shift in [2.74,2.76]:
 print('Case forward mm',shift,hits({'case':M['N40_case'].translate((shift,0,0))},beam))
for name in ('S44-body','joint'):
 D=load(name)
 assert old.keys()<=D.keys() and not new.keys()&D.keys()
 for k in A.keys()-new.keys()-R.keys():
  assert abs(A[k].Volume()-D[k].Volume())<.01 and max(abs(a-b)for a,b in zip(B(A[k]),B(D[k])))<.001
 S={k:v for k,v in D.items()if k not in old}|{k:A[k]for k in new}
 print(name,'records before, after, seated clashes',len(D),len(S),hits({k:A[k]for k in sorted(new)},S))
 P={k:v for k,v in S.items() if k not in M and not k.startswith(('N40_button','keeper')) and added.get(k,{}).get('lot')!='cover'}
 print(name,'retained, moving sweeps, pair count, clashes, receiver clashes',len(P),len(sweep),len(P)*len(sweep),hits(sweep,P),hits(R,P))
 x=B(P['runner_L'])[3]
 print('Unsupported past',x-cx,'mm without receiver. Last runner contact',x-B(floor)[0],'mm. Minimum single side unsupported final travel',500-x+B(floor)[0])
 if name=='S44-body':
  for mm in [1.49,1.51]:
   print('Lateral sweep deviation mm',mm,hits({k:v.translate((0,mm,0))for k,v in sweep.items() if k=='cheek_1' or k=='heel_1_259'},P))
print('Research only. Cables, support, stiffness and anti-drop arrest unqualified.')
