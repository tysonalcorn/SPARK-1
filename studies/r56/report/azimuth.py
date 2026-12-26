"""Necessary conditions for a supported pull after one front loss. No safety rating."""
from pathlib import Path
from math import sin,cos,radians,degrees,acos,hypot,atan2
from csv import DictReader
def table(f):
 with Path(f).open() as t:return list(DictReader(t))
t=next(r for r in table('../G52/studies/g52/results/weights.csv')if (r['head'],r['kit'],r['electric'],r['case'],r['unit'])==('S50A-L29','two','52_future','reach500','5.0'))
m,x,y,z=(float(t[k])for k in ('kg','x','y','z'))
# G52 stationary 500 g branch. Adverse offset toward loss, 2% fore grade budget, 1219 mm force.
scale=m*9.80665/1219
def rows(front=182):
 for s in (-1,1):
  u,v=-202-front,197*s+5
  beta=atan2(v,u)-s*acos(29.36875/hypot(u,v))
  base=((front-x-24-.02*z)*cos(beta)+(-5-y-24*s)*sin(beta))*scale
  yield base,-1000*sin(beta)*scale/m,abs(beta)
def limit(half=90,front=182):
 (a,u,l),(b,v,r)=rows(front)
 a1=max(0,l-radians(half));b1=max(0,r-radians(half))
 A=cos(a1);B=cos(b1)
 p=(A*b-B*a)/(B*u-A*v)
 return p,(a+u*p)/A,min((a+2*u)/A,(b+2*v)/B)
def root(f,lo,hi):
 assert f(lo)<=0<=f(hi)
 for _ in range(65):
  mid=(lo+hi)/2
  if f(mid)<0:lo=mid
  else:hi=mid
 return hi
for angle in [0,10,20,25,30,45,90]:
 print('half-angle, ideal shift kg m, ideal force N, force at +2 N',angle,*(round(n,4)for n in limit(angle)))
for i,label in ((1,'individually optimized'),(2,'+2 kg m')):
 print(label,'half-angle bound at 22.2 N',round(root(lambda a:22.2-limit(a)[i],0,90),4))
 X=root(lambda a:limit(90,a)[i]-22.2,182,270)
 print(label,'forward axle X lower bound, fork lever / initial',round(X,3),round((X-117)/65,4))
print('at 2 kg m, nominal yaw-normal load bound and project push',round(limit()[2],4),22.2)
assert 14<limit()[2]<16 and limit(30)[1]<22.2
