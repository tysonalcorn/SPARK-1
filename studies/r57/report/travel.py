"""R57 matched load transfer, doorway and parking checks, no loading instructions."""
import csv
from pathlib import Path
from itertools import product
# Import only the continuous force definitions (the module also runs its digital screens).
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
 import s52
def rows(p):
 with Path(p).open()as f:return list(csv.DictReader(f))
def emit(*z):print(*(round(j,7) if type(j)==float else j for j in z))
def close(a,b):assert abs(a-float(b))<1e-6,(a,b)
def one(table,**kw):
 r,=[r for r in table if all(float(r[k])==v for k,v in kw.items())]
 return r
def mech(t):return rows('../G54/studies/g54/results/'+t+'.csv')
def sysm(t):return rows('../S52/studies/s52/out/'+t+'.csv')
def rlimit(P,dx,dy,tail,sgn):
 a=0;b=.4
 for _ in range(30):
  f=(a+b)/2
  if all(s52.bounds((P,dx,dy,f*sgn),6.35+70-(70**2-(31.75/2)**2)**.5,tail,side)[0]for side in [-1,1]):a=f
  else:b=f
 return a
proof=sysm('proof')
for r in proof:
 P,=[p for p in s52.P if p[0]==r['pose'] and round(p[1],4)==round(float(one([i for i in sysm('Q_mass')if i['pose']==r['pose']],per_drive=float(r['unit']),extra=(2 if float(r['unit'])==6 else 0))['kg']),4)]
 t=min(rlimit(P,float(r['dx']),float(r['dy']),int(r['rear']),u)for u in (-1,1))
 close(t,r['symmetric_fraction'])
p=min(float(r['symmetric_fraction'])for r in proof)
w=float(one([i for i in sysm('Q_mass')if i['pose']=='park_test'],per_drive=5,extra=0)['kg'])*9.80665
emit('S52 checked rows, twist fraction, N per corner at 5 kg drive',len(proof),p,p*w)
for ang in (1,2,5):
 s=one(mech('seams'),width=629.7,h=6.35,gap=31.75,deg=ang)
 h=float(s['max_individual_error'])
 k=w*p/h
 emit(ang,'deg, max individual mm, nose margin mm, conditional N/mm, equal linear spring mean compression mm',h,float(s['nose']),k,w/(4*k))
for a in [236,278.35]:
 for datum in [-13,176]:
  r=one(mech('clear_width'),t=a,datum=datum,yaw=5,lost=0)
  m=(812.8-float(r['port'])-float(r['starboard']))/2-25
  close(m,r['recentered'])
  emit('half track, pivot, centered/recentered mm',a,datum,float(r['origin']),m)
for left,right in [(.6,.6),(.6,.2),(.2,.6)]:
 good=0;cnt=0
 for (pose,unit,extra),(dx,dy),tw in product([('park_test',5.,0),('margin',6.,2)],[(0,0),*product([-24,24],repeat=2)],[-.05,0,.05]):
  r=one([i for i in sysm('Q_mass')if i['pose']==pose],per_drive=unit,extra=extra)
  x=float(r['x'])+dx;y=float(r['y'])+dy;z=float(r['z'])
  a=.07;l=(1+y/236)/2;f=(x+202+a*z)/378
  for lf,rf in [(f*l+tw,(1-f)*(1-l)+tw),((1-f)*l-tw,f*(1-l)-tw)]:
   good+=int(a*l*1.5<=left*lf and a*(1-l)*1.5<=right*rf);cnt+=1
 rows0=[i for i in mech('stop_summary') if i['case']in ('diag1Off','diag2Off')and float(i['L'])==left and float(i['R'])==right and i['g']=='0.07' and i['n']=='4']
 assert good==sum(int(i['ideal_balance'])for i in rows0)
 emit('diagonal surviving, left/right grip, balanced at .07 g, count',left,right,good,cnt)
