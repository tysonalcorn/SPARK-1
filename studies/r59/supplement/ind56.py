"""R58 independent EE56 addendum. Digital analysis only. One argument is the exact EE56 review ZIP."""
from math import sqrt,ceil
from pathlib import Path
from zipfile import ZipFile
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
import io,sys
f=Path(sys.argv[1]).read_bytes()
assert sha256(f).hexdigest()=='4da166c2d1ed10be82b3769569d11731f16f40170308abd91c9364602f5a12a1'
z=ZipFile(io.BytesIO(f))
assert z.testzip() is None and len(set(z.namelist()))==63
def table(name):return list(DictReader(io.StringIO(z.read('hardware/electrical/ee56/tables/'+name+'.csv').decode())))
print('EE56 members, tables, data rows',len(z.namelist()),len([x for x in z.namelist()if '/tables/'in x]),sum(len(table(Path(x).stem))for x in z.namelist() if '/tables/'in x))
bom=[r for r in table('BOM56')if r['scope']=='study']
p=[r for r in bom if r['extUSD']!='TBD']
for t in p:assert Decimal(t['count'])*Decimal(t['USD'])==Decimal(t['extUSD'])
price=sum(Decimal(t['extUSD'])for t in p)
print('Priced, open/bundle, USD, delta from EE55',len(p),len(bom)-len(p),price,price-Decimal('2440.55'))
d=table('changes')
sub=4*(.08-.30)+.8-.287
assert abs(sub-sum(float(a['kg'])for a in d if a['system']in ('all','TEQ')))<1.e-6
for r in table('sizing'):
 if r['pose']!='park_test' or r['aux']!='TEQ' or r['head']!='L32':continue
 g=r['case']=='g'
 orig=110.50559958 if g else 110.79892847
 assert abs(orig+sub-float(r['kg']))<1.e-6
 m=orig+sub+(.005668 if g else .0082)
 print('Option %s, source kg %.6f, R58 common %.6f, drive allowance at 110 after 2.129 kg growth %.4f kg'%(r['case'],orig+sub,m,5+(110-m-2.129)/4))
V=[(0,53),(1,51.6),(5,50.5),(10,48.35),(15,46.4),(18,45.1),(20,44.4),(25,42.3),(27,40.6),(29.281,37)]
R=.08625
def bus(q,p,tail=0):
 a=q/.75
 for (i,u),(j,v) in zip(V,V[1:]):
  if i<=a<=j:
   E=u+(a-i)*(v-u)/(j-i)-2.2-R*tail
   return (E+sqrt(E**2-4*R*p))/2
 raise ValueError(a)
ph=table('phases')
m=table('mission')
def plan(option,route,n=1,j=1):
 def match(t):return [t['option'],t['mode'],t['route'],int(t['n']),int(t['j'])]==[option,'stress',route,n,j]
 row,=[r for r in m if match(r) and r['env']=='cold']
 return row,[r for r in ph if match(r)]
def run(t,side,extra=0):
 row,stages=t
 # Extra continuous DC load, at battery terminals, present also during pulse.
 peak=(255.08412885+2.1+(242*39.2/38.075)*(828/700) if side=='U'else float(row['Wd']))+extra
 tail=1.355 if side=='U' else 0.
 q=0.;elapsed=0;guard=None;reserve=None
 for r in stages:
  power=float(r[side+'_W'])+extra
  sec=float(r['duration_s'])
  n=ceil(sec/5)
  for _ in range(n):
   v=bus(q,power)
   if v<39.2 or power/v>40:return q,v,reserve,guard
   q+=power/v*sec/n/3600
   if q>15.6 and reserve is None:reserve=elapsed
   elapsed+=sec/n/60
   vm=bus(q,peak,tail)
   if (vm<40.5 or peak/vm+tail>20) and guard is None:guard=elapsed
 return q,vm,reserve,guard
for args in [('thermal','mixed3'),('sink_adverse','mixed3'),('thermal','mixed4'),('thermal','survey'),('thermal','survey',3,3),('thermal','desk',4,3),('sink_adverse','desk',4,3)]:
 t=plan(*args);r=t[0]
 print(*args)
 for side in 'UD':
  q,v,a,b=run(t,side)
  if r['integrated']=='0':
   if side=='U':
    assert abs(float(r['reserve_first'])-a)<.001
    print('U first reserve and guard minutes',round(a,3),round(b,3),'. No full route Ah credit')
   continue
  print(side,'Ah %.5f guard V %.5f reserve/guard min'%(q,v),*[None if x is None else round(x,3)for x in [a,b]])
  if r['integrated']=='1':assert abs(q-float(r[side+'Ah']))<1.e-5
  
  if args==('sink_adverse','mixed3') and side=='D':assert abs(float(r['guard405_first'])-b)<.001
  if args==('thermal','desk',4,3) or args[1]=='mixed3':
   l=-15;h=34
   for i in range(30):
    x=(l+h)/2
    w,vol,a,b=run(t,side,x)
    if w<=15.60 and vol>=40.5 and a is None and b is None:l=x
    else:h=x
   print('  limiting incremental DC W %.4f (negative means reduction needed)'%l)
t=plan('thermal','desk',4,3)
for p in [0.,.5]:
 q,vm,_,_=run(t,'U',p)
 print('desk field 3 extra W %.1f, upper margin Ah %.5f, guard %.4f V'%(p,15.6-q,vm))
 if p==0:
  print('  approximate remaining seconds at total 150 W until charge reserve %.2f'%((15.6-q)*bus(q,150)*3600/150))
  for extra_s in [15,20,30]:
   v=q
   for _ in range(extra_s):v+=150/bus(v,150)/3600
   print('  after',extra_s,'seconds at total 150 W, margin Ah %.6f'%(15.6-v))
print('No release. Separate packs and conditional assumed efficiency. DC changes applied to one rail per sensitivity.')

bins={r['id']:tuple(map(float,r['bounds'].split()))for r in table('stations56') if r['id'].startswith('XZ_')}
for axis,b1,b2 in [(1,'FR','FL'),(0,'BR','BL')]:
 pos=bins['XZ_'+b2][axis]-bins['XZ_'+b1][axis+3]
 print('facing gap between',b1,b2,round(pos,3),'mm vs horizontal 4 mm')
for r in table('thermal'):
 if r['opt']=='sink_adverse' and float(r['duty'])==1.:
  watts=float(r['peak_heat'])
  assert abs(45+watts*1.45-float(r['case45']))<.001
  print('TEQ 45 C nominal and +25% impedance case C',round(45+watts*1.45,2),round(45+watts*1.45*1.25,2))

