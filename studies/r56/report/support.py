"""G52 R56 independent equilibrium and force-direction checks. Offline. mm, N, kg."""
from csv import DictReader
from pathlib import Path
from itertools import combinations,product
from math import hypot,atan2,acos,degrees,cos,sin,pi,sqrt,tan,radians
from functools import lru_cache
W=list(DictReader((Path('../G52/studies/g52/results/weights.csv')).open()))
R=[t for t in W if (t['head'],t['kit'],t['electric'])==('S50A-L29','two','52_future') and (float(t['unit'])==5 or t['case']=='margin')]
assert len(R)==9
g=9.80665
def inputs(t):return tuple(map(float,(t[i]for i in ['kg','x','y','z'])))
def point(a,s):return -202-29.36875*cos(a),197*s-29.36875*sin(a)
def contact(a,b):return [(176,236),(176,-236),point(a,1),point(b,-1),(182,-5),(-229,-5)]
def area(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
@lru_cache(None)
def faces(a,b,lost,f,r,count):
 p=contact(a,b); levels=[0]*4+[f,r]
 use=[j for j in range(count)if j not in lost]
 out=[]
 for q in combinations(use,3):
  u,v,w=[p[i]for i in q];D=area(u,v,w)
  if abs(D)<1e-8:continue
  l,m,n=[levels[i] for i in q]
  sx=((m-l)*(w[1]-u[1])-(n-l)*(v[1]-u[1]))/D
  sy=((n-l)*(v[0]-u[0])-(m-l)*(w[0]-u[0]))/D
  h=l-u[0]*sx-u[1]*sy
  if hypot(sx,sy)>tan(radians(3)) or any(h+sx*p[j][0]+sy*p[j][1]>levels[j]+1e-6 for j in use):continue
  out.append((q,u,v,w,D,sx,sy,h))
 return out
def solve(x,y,z,a,b,lost,f=1.5,r=3.5,count=6):
 res=[]
 for q,u,v,w,D,sx,sy,h in faces(a,b,lost,f,r,count):
  c=(x+z*sx,y+z*sy)
  k=[area(i,j,c)/D for i,j in [(v,w),(w,u),(u,v)]]
  if min(k)<-1e-8:continue
  F=[0]*6
  for j,i in enumerate(q):F[i]=k[j]
  res.append((F,h+x*sx+y*sy+.5*z*(sx*sx+sy*sy)))
 return res
static=whole=fail=brake=press=both=singles=singleforce=0
ya=[]; req=[]; events=[]; endforces=[]
for t in R:
 m,x,y,z=inputs(t);N=g*m
 mobile=t['case']in ('park_test','empty','margin')
 for dx,dy,a,b in product([-24,0,24],[-24,0,24],[0,pi/2,pi,3*pi/2],[0,pi/2,pi,3*pi/2]):
  X=x+dx;Y=y+dy
  whole+=not solve(X,Y,z,a,b,(1,3))
  for i in range(4):
   B=solve(X,Y,z,a,b,(i,))
   static+=bool(B)
   for V,h in B:
    for j in (4,5):
     if V[j]>1e-8:events.append((j,N*h/1000,N*V[j]))
   for s in [-1,1]:
    shift=.07*z if mobile else .02*z+22.2*(1372 if t['case']=='panel'and s==1 else 1219)/N
    if not solve(X+s*shift,Y,z,a,b,(i,)):
     fail+=1;brake+=mobile;press+=not mobile
  if not mobile:continue
  for s in (-1,1):
   B=solve(X+s*.07*z,Y,z,a,b,(),count=4)
   assert B
   force=.07*N
   for j,tire_y in enumerate([236,-236]):
    bound=.6*min(v[j] for v,h in B)*N
    demand=.5*force*(1+Y/tire_y)
    req.append(.07*demand);ya.append(force*abs(tire_y-Y)/1000)
    both+=demand<=bound;singleforce+=force<=bound
    singles+=abs(ya[-1])<1e-8 and force<=bound
print('static successes, complete arm side failures, disturbed failures, brake, press',static,whole,fail,brake,press)
print('side demands, robust at mu 0.60, min/max yaw Nm one survivor, peak paired wheel Nm, one-side force-only, force+yaw',len(req),both,min(ya),max(ya),max(req),singleforce,singles)
assert (static,whole,fail,brake,press,both,singles)==(5184,1296,88,40,48,2572,0)
# Loss at a true tangent. Hold X and Z fixed. Compare separate longitudinal and oblique arm reactions.
m,x,y,z=inputs(next(t for t in R if t['case']=='reach500'))
N=m*g;thirty=[];offset=[]
for s in (-1,1):
 # Nose catch toward the remaining caster on the same side as the lost drive
 beta=atan2(s*197+5,-384)-s*acos(29.36875/hypot(384,s*197+5))
 nx=cos(beta);ny=sin(beta)
 X=x+24+.02*z;Y=y+24*s
 A=(182-X)*nx+(-5-Y)*ny
 delta=22.2*1219/N
 offset.append((A-delta)*m/(1000*ny))
 thirty.append((A-delta*cos(beta-radians(30*s)))*m/(1000*ny))
 A-=2000*ny/m;Y+=2000/m
 for q in (0,s*30,s*60,degrees(beta)):
  U=X+delta*cos(radians(q));V=Y+delta*sin(radians(q))
  d=(182-U)*nx+(-5-V)*ny
  lost=(int(s<0),)
  status=[int(bool(solve(U,V,z,beta,beta,lost,f=f))) for f in (1.5,2.5,3.5,5.5)]
  print('lost',('FR' if s<0 else 'FL'),'heading, push direction, planar mm, tilt OK at 1.5/2.5/3.5/5.5 front',*[round(v,4)for v in (degrees(beta),q,d)],status)
 print('force normal at planar edge after +2 kg m',A*N/1219)
print('lateral first moment kg m needed > FR and < FL at adverse oblique load',offset)
print('30 degree lateral first moment kg m needed > FR and < FL',thirty)
assert offset[0]>offset[1] and thirty[0]>thirty[1]
# Peak event at each catch rather than applying the rear geometry unconditionally to the front.
for j,L,d in [(4,74,11.5),(5,105,13.5)]:
 E=max(h for i,h,P in events if i==j);F=max(P for i,h,P in events if i==j)
 print('catch',j,'static J,N',E,F)
 for stroke in (1,2):
  Q=max(2*(P+h*1000/stroke)for i,h,P in events if j==i)
  # Force at axle. Critical combined X shear from horizontal and torsion, vertical direct shear.
  H=.35*Q; C=(L*Q+d*H)/28
  shear=hypot(C+H/2,Q/2)
  print('stroke, same-event peak N, tie-side shear N, 8.8 proof ratio equally shared vs one end',stroke,Q,shear,*[hypot(.55*21200,sqrt(3)*shear*u)/21200 for u in [.5,1]])
  axial=1.5*Q*(L-9+.35*d)/30
  print('axle-to-face lever mm, root concentrated combined proof fraction',L-9,hypot(.55*21200+axial,sqrt(3)*hypot(Q,H)/2)/21200)
  if j==4:
   # Four bolts at root face via original 96 reference. Reproduce original screening, not a rating.
   T=1.5*Q*(96+.35*13.5)/30
   print('legacy single M8 root, tie ratios',hypot(.55*21200+T,sqrt(3)*hypot(H,Q)/2)/21200,.55+T*30/28/21200)
for q in (1,.7):
 f=2*q/.07
 print('110 kg 2% descent remaining brake factor, net decel m/s2',q,f/110-g*.02)

