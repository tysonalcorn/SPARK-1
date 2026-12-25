# Replaying G36 wheel screens

Original calculation under the project MIT license. Use Python 3.11+ with CadQuery 2.7.0 and assertions enabled. Start at the project root in a separate working copy containing the S33 and G35 comparison inputs described in [the review](README.md). Save the block as a local Python script and run it once. It writes two tables in a fresh `g36-wheel-check` directory and refuses to reuse that directory. Inspect contact and near-zero separations even if Boolean volume vanishes. Small floating-point variation is possible across kernels. No hardware access.

```python
import cadquery as cq, csv, io, zipfile
from pathlib import Path
cq.Shape._bool_op.__defaults__=(False,)
src=Path.cwd()
f=src/"studies/s33/results"
out=Path("g36-wheel-check")
out.mkdir(exist_ok=False)
def read(p):return list(csv.DictReader(p.open()))
def data(csvfile,zfile,name):
 with zipfile.ZipFile(zfile)as z:
  return dict(zip([r['id'] for r in read(csvfile)],cq.Shape.importBrep(io.BytesIO(z.read(name))).Solids(),strict=True))
a=data(src/'cad/parts.csv',src/'cad/assembly.zip','assembly.brep')
for r in read(f/'exchange.csv')[:117]: del a[r['id']]
a.update(data(f/'parts.csv',f/'Frame.zip','Frame.brep'))
assert len(a)==1995
def omit(k):return k.startswith(('fork','wheelbolt')) or (k.startswith('G25_') and k.split('_')[-1] in ['tire','cap','rear','face','port0','port1','pilot'])
a={k:v for k,v in a.items() if not omit(k)}
assert len(a)==1961,len(a)
def b(s):
 r=s.BoundingBox()
 return [r.xmin,r.ymin,r.zmin,r.xmax,r.ymax,r.zmax]
bb={k:b(v)for k,v in a.items()}
rows=[]
for model,d,w,t,dr in [('MW250-100',100,35,124,92),('MW250-120',120,35,124,92),('MW500',160,50,145,145),('SU120',150,60,258,98),('Kinco',165,39.5,153.5,104),('MPW86',200,44,164.6,86.5),('MPW86-B',200,44,206.1,86.5)]:
 for y in ([236,240,244,248,252,256]if model.startswith("MW250")else[236]):
  for sign in (-1,1):
   edge=y+w/2
   for band,D,L,H in [('tire',d,edge-w,edge),('body',dr,edge-t,edge-w),('tails',dr,edge-t-30,edge-t)]:
    q=cq.Solid.makeCylinder(D/2,H-L,(-8,sign*L,d/2),(0,sign,0))
    x=b(q)
    short=hit=0
    near=999;nearest=''
    collisions=[]
    for k,v in bb.items():
     if max(max(x[i]-v[i+3],v[i]-x[i+3])for i in range(3))>10:continue
     short+=1
     dist=q.distance(a[k])
     if dist<near:near,nearest=dist,k
     if dist<1.e-5:
      vol=sum(abs(s.Volume())for s in q.intersect(a[k]).Solids())
      if vol>.0001:
       hit+=1;collisions.append(k+'='+str(round(vol,3)))
    rows.append([model,y*sign,band,D,L,H,short,hit,round(near,5)if near<=10 else '>10',nearest if near<=10 else '', ' | '.join(collisions),0])
with (out/'fit.csv').open('w')as stream:
 z=csv.writer(stream,lineterminator='\n')
 z.writerow('option,y_mm,zone,diameter_mm,abs_y0_mm,abs_y1_mm,within10_aabb,positive_pairs,distance_mm,nearest,overlaps_mm3,release'.split(','))
 z.writerows(rows)
assert len(rows)==102 and sum(r[7]for r in rows)==54

import csv,math
from pathlib import Path
o=out
g=list(csv.DictReader(open('studies/g35/results/mission.csv')))
opts=[('WD14030',141,10.63,0),('MPW86',200,20,7),('Kinco',165,21,14.6),('SU120',150,25,0),('MW250-120',120,16,0),('MW250-120',120,16,4),('MW250-100',100,16,0),('MW500',160,40,0)]
def calc(m,y,d,share,t,delta,track):
 M=m+delta
 N=9.80665*(share*M+share*abs(y)*m/(share*track+(1-share)*171))/2
 R=d/2000;h=.00635
 a=math.sqrt(2*R*h-h*h);b=R-h
 fact=1.5*N*(a+.055*R)
 return M,85*M/64.33761744,1.5*share*M*9.80665*a/2,N,1.5*N*a,fact,(a+.055*b)/(b-.055*a),60*.06/(math.pi*d*.001),t-fact
rows=[]
for name,d,t,dlt in opts:
 for track in ([236,244,248] if name.startswith("MW250") else [236]):
  for share in (.5,.7,.9):
   for k in ['fixed','cassette']:
    r=[calc(float(q['kg']),float(q['y']),d,share,t,dlt,track) for q in g if q['kind']==k]
    v=list(zip(*r))
    vals=[min(v[0]),max(v[0]),max(v[1]),max(v[2]),max(v[3]),max(v[4]),max(v[5]),max(v[6]),max(v[7]),min(v[8])]
    rows.append([name,track,k,len(r),share,t,dlt,*[round(j,6)for j in vals],sum(j[-1]<0 for j in r),0])

with (o/'sill.csv').open('w')as stream:
 z=csv.writer(stream,lineterminator='\n')
 z.writerow('module,half_track_mm,bay,case_count,drive_share,nominal_ref_Nm,added_pair_kg,min_kg,max_kg,max_scaled_W,max_centered_factored_Nm,max_heavy_N,max_heavy_gravity_factored_Nm,max_heavy_incl_drag_factored_Nm,mu_required,at_60mm_s_rpm,min_headroom_Nm,negative_headroom_count,release'.split(','))
 z.writerows(rows)

assert len(rows)==84
```
