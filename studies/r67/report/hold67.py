# SPDX-License-Identifier: MIT
"""Independent static edge replay by convex clipping, no optimizer. Forces in N and lengths in mm."""
from math import hypot,sqrt, copysign
from pathlib import Path
import sys,csv,collections
S=Path(sys.argv[1])
def read(name):
 with (S/(name+'.csv')).open() as f:return list(csv.DictReader(f))
bodies={(r['plan'],r['pose']):tuple(float(r[k]) for k in ('kg','x','y','z'))for r in read('mass')}
def cut(poly,a,b,h):
 # Intersect with a X + b Z <= h. Keep line segments and vertices.
 if not poly:return []
 out=[]
 x,z=poly[-1];p=a*x+b*z-h
 if abs(p)<1e-9:p=0.
 for u,v in poly:
  q=a*u+b*v-h
  if abs(q)<1e-9:q=0.
  if p*q<0:
   r=p/(p-q);out.append((x+r*(u-x),z+r*(v-z)))
  if q<=0:out.append((u,v))
  x,z,p=u,v,q
 return out
def study(row):
 key=row['plan']
 m,x,y,z=bodies[key,row['pose']]
 d,h,f,g,mu=[float(row[k])for k in ('heading','rise','phase','grade','muLip')]
 R=75.;G=31.75
 # Each side has prescribed total vertical and longitudinal reaction
 # from roll, yaw and translation. Only the division between axles is unknown.
 half=245.5 if key=='UK' else 217.5
 w=9.80665*m/hypot(1,g)
 front=(d>0)!=(f==1)
 de,df=(176*d,-198*d)if front else(-198*d,176*d)
 if sqrt(abs(h)*(2*R-abs(h)))<G:
  vertical=-abs(h)*.5+G*sqrt((R/hypot(G,h))**2-.25)
 else:vertical=R-abs(h)
 c=vertical/R;s=copysign(sqrt(1-c*c),h)
 # Flat X,Z are (q*g-X, q-Z). Edge normal is cZ-sX and tangent cX+sZ.
 alpha=de+R*s-df;beta=f*h-max(0.,h)
 demand=w*(d*x-z*g-(z-R)*f*h/374 -df+f*h*g)
 def side(sign):
  q=w*(1+sign*y/half)/2
  a=q*g
  fault=sign<0 and row['fault']!='intact'
  blockE=fault and front;blockF=fault and not front
  lim=mu/1.5
  # Bound |X| via flat-floor friction and nonnegative vertical edge reaction.
  # A retained edge roller has Z = cN+sT > 0 for this range of friction.
  p=[(-w,0.),(w,0.),(w,q),(-w,q)]
  if fault and row['fault']=='RF_absent':
   p=[(0.,0.)] if front else [(a,q)]
  else:
   p=cut(p,s,-c,-5.)
   p=cut(p,0.,1.,q-5.)
  for e in (-1.,1.):
   p=cut(p,lim*s+e*c,e*s-lim*c,0.)
   p=cut(p,-e,0.4,0.4*q-e*a)
   if blockE:p=cut(p,e*c,e*s,0.)
   if blockF:p=cut(p,-e,0.,-e*a)
  return p,a
 sides=[side(1),side(-1)]
 def works(t):
  lo=hi=0.
  bound=t/.1125
  for p,a in sides:
   for e in (-1.,1.):
    p=cut(p,e*c,e*s,bound)
    p=cut(p,-e,0.,bound-e*a)
   if not p:return False
   z0=[alpha*Z+beta*X for X,Z in p]
   lo+=min(z0);hi+=max(z0)
  return lo-1e-6<=demand<=hi+1e-6
 hi=1000.
 if not works(hi):return None
 lo=0.
 for i in range(34):
  t=(lo+hi)/2
  if works(t):hi=t
  else:lo=t
 return hi
d=collections.defaultdict(list);mx=0.
rows=read('edgeHold')
for r in rows:
 t=study(r);assert (t is not None)==bool(int(r['eq'])),(t,r)
 if t is not None:
  err=abs(t-float(r['Nm']));assert err<1e-5,(err,t,r)
  mx=max(mx,err)
 d[r['plan'],r['pose'],r['fault'],abs(float(r['rise']))].append(t)
assert len(rows)==1024 and mx<1e-6
print('All 1024 equilibrium and minimum static torque comparisons matched within 1e-6 Nm.')
print('Counts across both travel directions, phases, signed steps, grades and friction assumptions.')
for k,v in sorted(d.items()):
 if k[0]!='UK' or k[1]!='park':continue
 q=[t for t in v if t!=None]
 print(*k,len(v),'poses, no balance at any torque',len(v)-len(q),'feasible at 5/7/11.5',*[sum(t<=b for t in q)for b in (5,7,11.5)],'peak finite Nm','%.3f'%max(q) if q else '-')
for k,v in d.items():
 if k[2]=='RF_free':assert v==d[k[0],k[1],'RF_slip',k[3]]
print('RF_free and RF_slip are identical in this model. A contact with zero applied braking already has zero tangent force.')
print('This is static force balance. It does not model a jam, tread damage, detachment impulse or arrest trajectory.')
