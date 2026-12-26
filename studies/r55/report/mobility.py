"""R55 independent G51 quasi-static comparisons, mm, kg, N. Run in report. No device interface."""
import csv
from math import sin,cos,asin,acos,atan2,hypot,radians,degrees,sqrt
from itertools import product
from pathlib import Path
g=9.80665
from reference import resolve
def rows(n):return list(csv.DictReader(resolve(Path('../G51/studies/g51')/(n+'.csv')).open()))
def dot(a,b):return sum(t*y for t,y in zip(a,b))
def det(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
def ends(P,c):
 out=[]
 for i in range(4):
  t=[P[j] for j in range(4)if j!=i]
  a,b,d=t;D=det(*t)
  x=[det(c,b,d)/D,det(a,c,d)/D,det(a,b,c)/D]
  if min(x)>=-1e-9:x.insert(i,0);out.append(x)
 assert len(out)==2
 return out
def front(a=0,b=0):
 return [(176,236),(176,-236),(-202-30*cos(a),197.5-30*sin(a)),(-202-30*cos(b),-197.5-30*sin(b))]
B=rows('basis/controller_mass')
P=rows('basis/passive_mass')
A=rows('results/axle_mass')
M=rows('results/mass')
def pick(t,unit=5):return t['branch']=='yaw comparison'and float(t['unit'])==unit
def total(r):return sum(float(t['kg'])for t in r)
src=next(t for t in B if pick(t))
mass=float(src['kg'])-total(P)+total(A)
cg=[(float(src['kg'])*float(src[k])+sum(s*float(t[k])*float(t['kg'])for rs,s in [(P,-1),(A,1)]for t in rs))/mass for k in 'xyz']
nom=next(t for t in M if pick(t)and t['case']=='park_test')
for v,k in zip([mass]+cg,['kg','x','y','z']):assert abs(v-float(nom[k]))<1e-4
saved=10-total(A)-next(float(t['kg'])for t in rows('basis/moments')if 'mounts removed'in t['step'])
print('new caster pair kg, difference from fixed, saving vs four, loaded CG',total(A),total(A)-total(P),saved,mass,cg)
assert abs(saved-float(nom['net_saved']))<1e-5

# Door clearance using all vehicle bounds, maximum support over a continuous angle interval.
items=rows('results/vehicle')
V=[(xx-176,yy)for r in items for v in [list(map(float,r['bounds'].split()))]for xx in (v[0],v[3])for yy in(v[1],v[4])]
print('vehicle occurrences, pivot diameter with allowance',len(items),2*max(hypot(x,y)for x,y in V)+50)
for deg in (0,5,10):
 h=radians(deg)
 r=[x*sin(a)+y*cos(a)for x,y in V for a in (-h,h,max(-h,min(h,atan2(x,y))),max(-h,min(h,atan2(-x,-y))))]
 print('door +/- deg, fixed worst mm, best constant lateral shift (+Y), room then',deg,381.4-max(map(abs,r)),-(max(r)+min(r))/2,381.4-(max(r)-min(r))/2)
# Rigid loss of right front at tangent and nominal caster. Point roller idealization.
phi=atan2(-433.5,-378)+acos(30/hypot(378,433.5))
def drop(x,y,z,m,a):
 p=front(0,a);u,v=p[0],p[3];length=hypot(v[0]-u[0],v[1]-u[1])
 d=det(u,v,(x,y))/length
 assert d>0 and det(u,v,p[2])<0
 q=det(u,v,(25.2,-224.2))/length
 t=atan2(2,q);J=m*g*(d*sin(t)+z*(1-cos(t)))/1000
 print('FR loss deg, deficit mm, moment Nm, point catch angle deg, potential J',degrees(a)%360,d,d*m*g/1000,degrees(t),J)
for r,dx,dy in [(nom,0,0),(next(t for t in M if pick(t)and t['case']=='reach500'),24,-24)]:
 for a in (0,phi):drop(float(r['x'])+dx,float(r['y'])+dy,float(r['z']),float(r['kg']),a)
# Endpoints and midpoint of the normal-force interval. No compliance or backup reaction.
count=twice=paired=pairN=unilateral=unilatN=fail=steps=zero=0
peak=torque=friction=one=yaw=worst=0
pivot=[0,0,0]
for r in M:
 if not(pick(r) or (r['case']=='margin' and r['branch']=='yaw comparison')):continue
 drive=r['case']in('margin','park_test','empty')
 m,x,y,z=[float(r[k])for k in ('kg','x','y','z')]
 W=g*m
 for dx,dy in product((-24,0,24),repeat=2):
  X,Y=x+dx,y+dy
  if drive:
   # Add individual tire limits during steady slow pivots. Drag along each aligned caster.
   for s in [-1,1]:
    q=front(*(atan2(v,-378)+s*acos(30/hypot(378,v)) for v in (197.5,-197.5)))
    u,v=ends(q,(X,Y))
    feasible=[]
    for n in (u,v,[(a+b)/2 for a,b in zip(u,v)]):
     fx=fy=mz=0
     for (a,b),f in zip(q[2:],n[2:]):
      radius=hypot(a-176,b)
      fx+=.055*f*s*b/radius;fy-=.055*f*s*(a-176)/radius;mz-=.055*f*s*radius
     rem=[(.6*w)**2-((mz*t/236-fx)/2)**2 for w,t in zip(n[:2],[1,-1])]
     feasible.append(min(rem)>=0 and sum(sqrt(max(k,0))for k in rem)>=abs(fy))
    pivot[0]+=1;pivot[1]+=feasible[2];pivot[2]+=all(feasible)
  for a,b in product((0,90,180,270),repeat=2):
   p=front(radians(a),radians(b));u,v=ends(p,(X,Y))
   load=m*max(u[2:]+v[2:]);count+=1;peak=max(load,peak);twice+=2*load>100;zero+=min(u[:2]+v[:2])<1e-7
   if drive:
    f=min(sum(u[:2]),sum(v[:2]));fm=max(u[:2]+v[:2])
    for lip,gap,drag in ((3,0,.055),(6.35,0,.055),(6.35,31.75,.07)):
     def triangle(R):
      rise=sqrt(R**2-(gap*.5)**2)-lip
      return sqrt(R**2-rise**2),rise
     aa,h=triangle(37.5);req=1.5*((1-f)*aa/h+drag)/f
     torque=max(torque,1.5*W*(fm*triangle(70)[0]+70*drag)/1e3)
     friction=max(friction,req);steps+=1;fail+=req>.60
   if a!=b or a not in (0,180):continue
   for (ax,F),s in product(([(.07,0),(.02,0)]if drive else[(.02,22.2),(.02,-22.2)]),[-1,1]):
    x1=X+s*z*ax+(1372 if r['case']=='panel'else 1219)*F/W
    L,R=ends(p,(x1,Y));T=s*ax*W+F;M0=Y*s*ax*W-265*F
    d=[abs(T+j*M0/236)*.5 for j in (1,-1)]
    for n in [L,R,[(l+r)/2 for l,r in zip(L,R)]]:
     for mu in [.2,.35,.6,.8]:
      pairN+=1;paired+=all(t<=mu*W*w+1e-8 for w,t in zip(n,d));worst=max(worst,max(d)*.07)
      for w,arm in zip(n,[236,-236]):
       residual=abs(arm*T-M0)/1000
       yaw=max(yaw,residual);unilatN+=1
       one+=abs(T)<=mu*W*w
       unilateral+=abs(T)<=mu*W*w and residual<1e-7
print('support, zero front endpoint, peak rear kg, twice > 100 kg',count,zero,peak,twice)
print('pivot near-static, midpoint OK, endpoints plus midpoint OK',*pivot)
print('edge rows, failed, peak torque Nm, max mu, phase at .65 and .8',steps,fail,torque,friction,*[torque*247/(7360*.0884*k)for k in [.65,.80]])
print('arrest pair n, pass, single n, force-only, balanced, peak wheel Nm, unresolved yaw Nm',pairN,paired,unilatN,one,unilateral,worst,yaw)
assert (count,twice,steps,fail,pairN,paired,unilatN,unilateral)==(1296,123,2592,2127,7776,6535,15552,0)

