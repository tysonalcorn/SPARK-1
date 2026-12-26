"""Independent joint screen, DC feed and motion cases remain conditional."""
from pathlib import Path
from math import sqrt, cos, radians, hypot
import csv,hashlib
from collections import defaultdict,Counter
def table(p):return list(csv.DictReader(Path(p).open()))
e=Path('../EE49/hardware/electrical/ee49/tables')
g=Path('../G48/studies/g48/results')
for r in table('../L26/pins.csv'):
 if r['snapshot'].startswith('EE49'):
  f=e/r['file'].removeprefix('EE49-')
  assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
  print('EE49 input exact L26 snapshot',f.name)
by=defaultdict(list)
key=lambda r:tuple(r[k]for k in 'tag upper condition Rph mode route legs'.split())
for r in table(e/'legs.csv'):by[key(r)].append(r)
tally=Counter()
for r in table('../L26/EE49-head.csv'):
 leg=by[key(r)]
 assert leg
 lo=min(float(x['minU'])for x in leg)
 assert abs(lo-float(r['minU_seen']))<1e-5
 flag='incomplete' if any(x['full_trace']=='0'for x in leg)else ('fails' if lo<44 else 'floor_only')
 assert flag==r['bare_44V_screen']
 tally[flag]+=1
 if key(r)[:5]==('reg','split50','service','0.12','stress') and r['route'] in ('mixed3','mixed4','desk'):print('L26 stress',r['route'],lo)
print('44 V upstream screen',tally)
u=[r for r in table(e/'upper.csv') if r['variant']=='eRob']
print('rated scale weak V minimum',min(float(x['Vweak'])for x in u))
park,tray=[next(r for r in table(g/'mass.csv')if r['pose']==name)for name in ('park','tray6')]
def vector(r):
 return [float(r['kg'])*float(r[j])for j in 'xyz']
for w in table(e/'mass_review.csv'):
 m=float(w['kg']);W=m*9.80665;R=.0675
 for b in (park,tray):
  x,y,z=[(a-h+k)/m for a,h,k in zip(vector(w),vector(park),vector(b))]
  alpha=.5+(x+13+24)/378
  beta=.5+(-y+24)/472
  for gap in (0,.03175):
   h=.00635+R-sqrt(R*R-(gap/2)**2)
   lever=sqrt(h*(2*R-h))
   limit=(23.6/(1.5*W)-.07*R)/lever
   lower=max(alpha/2.,alpha+beta-1)
   upper=min(alpha,beta)
   demand=lambda f:1.5*W*(f*lever+.07*R)
   print('Mass case, motion, gap mm / front share required min / cap / torque limits / peak ratio equivalent torque at 19A',w['item'],b['pose'],gap*1000,*[round(v,5)for v in (lower,limit,demand(lower),demand(upper),19*75/68.4)])
# Floor fall and energy at the first contact of actual drive housing after loss of one tire.
for row in Path('base.txt').read_text().splitlines():
 if not ('_body height' in row):continue
 angle,travel,drop=map(float,row.split('mm [')[1].strip(' ]').split()[1:])
 energy=1.25*float(park['kg'])*9.80665*drop*.001
 for initial in (2,3):
  stroke=travel-(initial-2)*cos(radians(angle))
  print('lost',row.split()[0],'gap / stroke / 1.25x J / linear spring end N / absorbed J if 1670N linear at 5.8mm',initial,*[round(n,4)for n in (stroke,energy,2000*energy/stroke,.5*1670*stroke**2/5.8/1000)])
# D52 ear sensitivity. 80 g protected stub at connector center plane Y=316, 4.6656 g removed at Y=325. Cover credit intentionally omitted.
r=next(t for t in table('../S47/studies/s47/results/ear.csv')if t['state']=='D52 S47' and float(t['toe_mm'])==20 and float(t['pry'])==1.5)
for m_add in (0,.080):
 m=float(r['D_kg']); q=m*float(r['arm_mm'])
 if m_add:
  m+=m_add-.0046656
  q+=m_add*(316-128)-.0046656*(325-128)
 f=4.5*9.80665*m
 eq=hypot(5000+1.5*f*q/m/20,sqrt(3)*f)
 toe=1.5*f*q/m/(sqrt(11600**2-3*f*f)-5000)
 print('ear force sensitivity kg, equivalent N, min toe mm',m,eq,toe)
# A single shield mesh at X +180 and exact base-plane area. This is neither live adhesion nor finish evidence.
import numpy as np,zipfile
with zipfile.ZipFile('../S47/studies/s47/print/oriented.zip') as z:
 mesh=np.frombuffer(z.read('shield.stl')[84:],dtype=[('normal','<3f4'),('face','<9f4'),('tag','<u2')])['face'].astype(float).reshape((-1,3,3))
for plane in (mesh[:,:,2].min(),mesh[:,:,2].max()):
 a,b,c=mesh[np.all(abs(mesh[:,:,2]-plane)<1e-4,axis=1)].transpose((1,0,2))
 print('shield face z / nominal planar area mm2',plane,round(np.abs(np.cross(b-a,c-a)[:,2]).sum()/2,2))

from decimal import Decimal as D
items={r['line']:r for r in table(e.parent/'delta.csv')}
kits=D(items['B1']['quantity'])*D(items['B1']['USD_each'])
assert kits==D(items['B1']['USD_reference'])==D(items['B3']['USD_reference'])
assert items['B2']['USD_reference']=='included'
print('B30 one set, two sets (reference only)',kits,kits*2)
before,after=table(e/'mass_review.csv')[:2]
extra=float(after['kg'])-float(before['kg'])
my=float(after['kg'])*float(after['y'])-float(before['kg'])*float(before['y'])
for r in table(g/'modules.csv'):
 if r['item']!='bay':continue
 for add in ([False,True]if r['side']=='D'else [False]):
  b=float(r['kg'])
  m=b+extra*add
  M=(b*(abs(float(r['y']))-128)+add*(my-extra*128))*4.5*9.80665
  F=m*4.5*9.80665
  T=hypot(5000+1.5*M/20,sqrt(3)*F)
  if not add:
   a=next(t for t in table(g/'ears.csv')if t['side']==r['side']and t['bolts']==t['ears']=='1')
   assert abs(float(a['M6_eq'])-T)<.001
  print('G48 bay, D49 bracket, kg / moment Nm / M6 eq N, one ear and one remaining bolt',r['side'],add,round(m,5),round(M*.001,4),round(T,3))

