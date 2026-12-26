"""R57 independent planar grip bounds. Run in report. Optional S52 root and G54 root.
Recompute feasibility by clipping an admissible front-force polygon. No vehicle control."""
from itertools import product
from math import hypot,sqrt
from pathlib import Path
import sys,csv
s=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../S52/studies/s52')
g=Path(sys.argv[2]) if len(sys.argv)>2 else Path('../G54/studies/g54')
def rows(f):
 with f.open()as i:return list(csv.DictReader(i))
poses=[(r['pose'],*[float(r[k]) for k in ('kg','x','y','z')]) for r in rows(s/'out/Q_mass.csv')
 if (r['pose'],float(r['per_drive']),int(r['extra'])) in (('park_test',5,0),('margin',6,2))]
assert len(poses)==2
phases={'front':(0,1),'rear':(2,3),'LF':(0,),'RF':(1,),'LB':(2,),'RB':(3,)}
def feasible(pose,delta,phase,th,mu,tw,track=236):
 _,mass,x,y,z=pose
 w=mass*9.80665;x+=delta[0];y+=delta[1]
 side=(1+y/track)/2
 cl=phases[phase]
 aft=min(cl)>=2
 if aft:x-=(z-70)*6.35/378
 c=[1-th/70 if i in cl else 1 for i in range(4)]
 sn=[sqrt(1-j*j) for j in c]
 hx=[(176 if j<2 else -202)+70*sn[j] for j in range(4)]
 hz=[6.35 if i in cl or (i<2 and aft) else 0 for i in range(4)]
 # Total vertical forces on each side and longitudinal traction on that side
 # are fixed by pitch-independent force, roll and yaw equations.
 a=(side,1-side,-side,side-1)
 b=(tw,-tw,side-tw,1-side+tw)
 den=sum(t*v for t,v in zip(hx,a))
 rhs=x-z*.07-sum(t*v for t,v in zip(hx,b))
 lim=7.6*.167*7360/247*.65/(.07*w)
 def evaluate(u0,u1):
  u=(u0,u1,.07*side-u0,.07*(1-side)-u1)
  # Eliminate total front fraction with the lateral-axis moment equation.
  f=(rhs+sum(t*v for t,v in zip(hz,u)))/den
  for i in range(4):
   v=a[i]*f+b[i]
   n=c[i]*v-sn[i]*u[i];t=sn[i]*v+c[i]*u[i]
   yield from (n-5/w,t,mu*n-1.5*t,lim-1.5*t)
 # Continuous feasible polygon in U front left and front right, fractions of weight.
 poly=[(-2.,-2.),(2.,-2.),(2.,2.),(-2.,2.)]
 for offset,px,py in zip(evaluate(0,0),evaluate(1,0),evaluate(0,1)):
  p=[];X,Y=poly[-1]
  prev=offset+(px-offset)*X+(py-offset)*Y
  for i,j in poly:
   q=offset+(px-offset)*i+(py-offset)*j
   if (q<0)!=(prev<0):
    frac=prev/(prev-q)
    p.append((X+(i-X)*frac,Y+(j-Y)*frac))
   if q>=0:p.append((i,j))
   prev=q;X=i;Y=j
  if not p:return False
  poly=p
 return True
R=70;gap=31.75;h=6.35
delta=gap/2-h*sqrt((R/hypot(gap,h))**2-.25)
track=rows(g/'results/track.csv')
grid=list(product(poses,[(0,0),*product([-24,24],repeat=2)],phases))
for method,u in [('additive',gap/2),('two corners',delta)]:
 th=h+R-sqrt(R**2-u**2)
 def score(mu,tw,span=236):
  return sum(feasible(p,o,k,th,mu,f,span) for p,o,k in grid for f in (-tw,0,tw))
 print(method,'depth mm',round(th,6))
 for t in (236,278.35):
  scores=[]
  for mu in (.6,.65,.70,.84):
   n=score(mu,.05,t)
   if method=='additive':
    r,=[r for r in track if float(r['t'])==t and float(r['mu'])==mu]
    assert n==int(r['clear']),(n,r)
   scores.append(n)
  print(t,'track half-width, scores /180 at .60 .65 .70 .84',*scores)
 def bound(check):
  lo=0;hi=1
  for _ in range(21):
   m=(lo+hi)/2
   if check(m):hi=m
   else:lo=m
  return hi
 for tw in [0,.025,.05]:
  print('twist, mu .60 score, required mu',tw,score(.6,tw),round(bound(lambda mu:score(mu,tw)==180),6))
 if score(.6,0)==180:
  eps=bound(lambda tw:score(.6,tw)<180)
  print('allowable +/- twist at .60, N per corner at parked mass',round(eps,6),round(eps*9.80665*next(p[1] for p in poses if p[0]=='park_test'),3))
 # With all four wheels sliding at equal friction, the steady pitch equation
 # loses rear reaction at a/g=(front coordinate - x)/z.
print('lowest full skid rear-lift g at +24 mm longitudinal bias',min(round((176-p[2]-24)/p[4],6) for p in poses))

sets=rows(s/'out/grid_error.csv')
for phase in ('front','rear'):
 good=0;total=0
 for pose,delta,tw in product(poses,[(0,0),*product([-24,24],repeat=2)],[-.05,0,.05]):
  unit=5 if pose[0]=='park_test'else 6
  r,=[r for r in sets if r['pose']==pose[0] and float(r['unit'])==unit and (float(r['dx']),float(r['dy']))==delta and float(r['twist' if 'twist'in r else 'bias'])==tw and int(r['rear'])==int(phase=='rear')]
  ok=feasible(pose,delta,phase,h+R-sqrt(R**2-(gap/2)**2),.6,tw)
  assert int(ok)==int(r['LP'])==int(r['sample'])
  total+=1;good+=int(ok)
 print('common whole axle',phase,good,'/',total)

