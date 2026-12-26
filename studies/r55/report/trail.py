"""R55 S50-A support, grip and retention. Quasi-static sensitivities only."""
from pathlib import Path
from csv import DictReader
from math import sin,cos,sqrt,hypot,acos,asin,atan2,pi,degrees
from itertools import product
def rows(n):return list(DictReader((Path('../S50/studies/s50/out')/(n+'.csv')).open()))
def data(r):return [float(r[k]) for k in ('kg','x','y','z')]
def arm(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def reactions(X,Y,l,r):
 P=[(176,-236),(176,236),(-202-t*cos(l),197-t*sin(l)),(-202-t*cos(r),-197-t*sin(r))]
 C=(X,Y);f=[];w=[]
 for i in range(4):
  Q=[v for j,v in enumerate(P) if j!=i]
  a,b,c=Q
  n=[arm(b,c,C),arm(c,a,C),arm(a,b,C)]
  if min(n)<-1e-8:continue
  n.insert(i,0)
  f.append((n[0]+n[1])/sum(n));w.append(max(n[2:])/sum(n))
 return min(f),max(w)
def loss(x,y,r=0):
 a=(-378-t*cos(r),-433-t*sin(r))
 return arm((0,0),a,(x-176,y-236))/hypot(*a)
poses=rows('poses');g=9.80665;t=29.36875;R=38.1;L=378+t
phi=atan2(-433,-378)+acos(t/hypot(378,433))
h=6.35+R-sqrt(R*R-(31.75/2)**2)
s=sqrt(2*R*h-h*h)/(R-h)
def deficit(m,f,sf=1.5):return m*g*((s*(1-f)+.07)*sf-.6*f)
fixed=next(data(r)for r in poses if r['candidate']=='S50A-fixed'and r['case']=='park_test'and float(r['unit'])==5)
for a in poses+rows('E52-mass'):
 if a['case']!='park_test'or float(a['unit'])!=5:continue
 label=a.get('candidate','EE52-'+a.get('branch',''))
 if label.startswith('G51'):continue
 m,x,y,z=data(a);f=(x+L-176)/L
 print(label,'kg, FR deficit mm forward/tangent, compound assist N without/with 1.5',*[round(v,4)for v in (m,loss(x,y),loss(x,y,phi),deficit(m,f,1),deficit(m,f))])
m,x,y,z=fixed
need=(s+.07)/(s+.6/1.5);X=176-L*(1-need)
print('target f, X shift, tangent angle, FR deficit after shift, tip g before/after',need,X-x,degrees(phi)%360,loss(X,y,phi),(176-x)/z,(176-X)/z)
for direction in [-1,1]:
 a=asin((70-R+direction*6.35)/hypot(L,70-R))-atan2(70-R,L)
 print('high-floor incursion mm (descent then ascent)',max(0,direction*6.35)+40-R-(L-150.8)*sin(a)-(42-R)*cos(a))
p=0;count=bad=0;mx=0;yaw=0
for a in poses:
 if a['candidate']not in ('S50A-fixed','S50A-L28yaw'):continue
 m,x,y,z=data(a)
 if a['case']=='park_test':
  for dx,dy in product((-24,0,24),repeat=2):
   yaw=max(yaw,m*g*.1*(236+abs(y+dy))*.001)
   for shift,u,v in product([0,-22200/(m*g),z*.10,310/m],range(8),range(8)):
    p=max(p,m*g*reactions(x+dx+shift,y+dy,u*pi/4,v*pi/4)[1])
 if a['candidate']!='S50A-fixed'or not(a['case']=='margin'or (a['case']in ('empty','park_test') and float(a['unit'])==5)):continue
 for dx,dy,u,v in product((-24,0,24),(-24,0,24),range(4),range(4)):
  count+=1;bad+=loss(x+dx,y+dy,v*pi/2)>0
  mx=max(mx,deficit(m,reactions(x+dx,y+dy,u*pi/2,v*pi/2)[0]))
print('matched fixed, FR outside, worst assist N, 0.10g one-side yaw Nm',count,bad,mx,yaw)
W=2*p;M=W*(197+t-125.2+.6*104.775)
print('peak static rear N, 2x kg, 2x moment Nm, root axial N, caster load N',p,W/g,M/1000,M/92+.60*W,W*(t-22.225+.60*104.775)/44.45)
assert count==bad==864 and abs(p-571.44)<.01
assert abs(loss(fixed[1],fixed[2])-69.36)<.01 and abs(deficit(fixed[0],(fixed[1]+L-176)/L)-220)<.01

