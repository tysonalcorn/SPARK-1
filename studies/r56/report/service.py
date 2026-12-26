from pathlib import Path
import sys,csv,math
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
g=Path('../G52/studies/g52/results')
def rows(f):return list(csv.DictReader(f.open()))
def ids(f):return [r['id']for r in rows(f)]
def read(shape,names):return dict(zip(names,cq.Shape.importBrep(str(shape)).Solids(),strict=True))
def box(q):
 b=q.BoundingBox();return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def conflict(q,t):return sum(abs(z.Volume()) for z in q.intersect(t).Solids())
def valid(u,v):return max(abs(i-j)for i,j in zip(box(u),box(v)))<.001 and abs(u.Volume()-v.Volume())<max(1.e-4,v.Volume()*1.e-7)
def load():
 r=Path(sys.argv[1])/'studies/r54';p=Path(sys.argv[2])/'studies/r55'
 def group(x,table):
  a={};data={}
  for row in rows(x/table):
   t=row['file']
   if not t:continue
   if t not in data:data[t]=cq.Shape.importBrep(str(x/t)).Solids()
   a[row['id']]=data[t][int(row['solid_index'])]
  return a
 orig=group(r/'native','order.csv'); a=orig.copy()
 patch=r/'derived/drive';change=group(patch,'delta.csv')
 for row in rows(patch/'delta.csv'):
  k=row['id'];n=row['native_id'];action=row['action']
  if n:del a[n]
  if action=='rename':a[k]=orig[n]
  elif action!='remove':a[k]=change[k]
 s=p/'S50/studies/s50/out';l=p/'L29'
 for k in ids(s/'retired.csv')+['D24_exclusion','S25_dummy']:del a[k]
 a.update(read(s/'assembly.brep',(s/'order.txt').read_text().splitlines()))
 assert len(a)==2345
 for t in rows(l/'increment.csv'):
  if t['action']=='remove':del a[t['id']]
 a.update(read(l/'unit.brep',ids(l/'parts.csv')))
 assert len(a)==2394
 for k in ids(g/'removed_mass.csv'):del a[k]
 kit=read(g/'support.brep',ids(g/'support.csv'))
 assert len(kit)==24 and a.keys()&kit.keys()=={'transverse_1','transverse_0'}
 a.update(kit)
 assert len(a)==2380
 print('reconstructed ids',len(a),'support items valid',sum(k.isValid()for k in kit.values()))
 if (g/'vehicle.brep').exists():
  o=read(g/'vehicle.brep',ids(g/'vehicle.csv'))
  diff=[k for k in o if k not in a or not valid(a[k],o[k])]
  print('archive different ID, bounds or volume',len(diff),diff[:10])
  ex=cq.importers.importStep(str(g/'support.step')).val().Solids()
  print('archive STEP valid and matched',sum(x.isValid()and valid(x,y)for x,y in zip(ex,kit.values(),strict=True)))
  assert not diff
 return a
def test(v):
 b={k:box(q)for k,q in v.items()}
 print('mm width length mast',*[round(max(q[i+3]for q in b.values())-min(q[i]for q in b.values()),4)for i in (1,0,2)])
 def hits(q,omit):
  t=box(q);res=[]
  for k in sorted(b):
   if k in omit or any(min(t[i+3],b[k][i+3])-max(t[i],b[k][i])<1e-5 for i in range(3)):continue
   c=conflict(q,v[k])
   if c>1.e-4:res.append((k,round(c,3)))
  return res
 for station,X,Z,axle in [('F52_',182,51.5,'1'),('R52_',-229,53.5,'0')]:
  F=station
  tire,shaft,head,disc,hub=(v[F+k]for k in ['TR622102','pin','M6','disc','fork'])
  bare={F+'pin',F+'M6',F+'disc'}
  print(F,'rotation axis XZ',X,Z)
  # Exact cylinder sweeps of the shoulder and core. No tool or bearing compliance.
  for d in [3.5,3.6,58.2,62,92.5]:
   sh=cq.Solid.makeCylinder(11,2.5+d,(X,-36.5-d,Z),(0,1,0))
   core=cq.Solid.makeCylinder(7.5,58.2+d,(X,-34-d,Z),(0,1,0))
   print('pull',d,hits(sh,bare),hits(core,bare))
  print('keeper 18.5 mm stroke',hits(cq.Solid.makeCylinder(5,24.5,(X,26.7,Z),(0,1,0)),bare))
  for t in (.001,.02,.05,.06):
   print('center drift mm, pin to wheel and fork overlap mm3',t,round(conflict(shaft.translate((t,0,0)),tire),5),round(conflict(shaft.translate((t,0,0)),hub),5))
  # Conservative bounding prism for direct downward release after a 62 mm withdrawal.
  path=cq.Solid.makeBox(22,60.7,140+Z+11,(X-11,-36.5-62,-140))
  print('pin vertical sweep after 62, hits',hits(path,bare))
  # Capture of wheel and two spacers. Exclude intended contact of shared boundary only.
  mov=bare|{F+'TR622102',F+'spacer0',F+'spacer1'}
  print('wheel vertical, indexed hits',[(d,hits(tire.translate((0,0,-d)),mov))for d in [0,1,6,20,45,70,95,120]])
  for s in [1,-1]:
   j=('L' if s>0 else 'R')+'tie_'+axle+'_'
   for z in [26,54]:
    x=108 if axle=='1'else -124
    key=j+str(z)
    print('tie driver',key,hits(cq.Solid.makeCylinder(3.6,130,(x,s*133.2,z),(0,s,0)),{key}))
  # Test whole cassette dropping after the tie screws are absent. No plan to remove loaded fasteners.
  bound={j for j in b if j.startswith(F)}|{'transverse_'+axle}
  omit=bound|{j for j in b if 'tie_'+axle+'_' in j}
  for d in [1,12,45,90,145]:
   print('bar and catch module vertical mm, contacts',d,[(j,k)for j in sorted(bound)for k in hits(v[j].translate((0,0,-d)),omit)][:6])
if __name__=='__main__':test(load())

