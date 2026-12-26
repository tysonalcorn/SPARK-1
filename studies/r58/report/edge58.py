"""One S53 witness after the tire leaves the floor. Four contact vertical reactions, three powered tangential reactions.
Planar rolling slices at the oblique lip, no lateral force. No physical or motion approval."""
import csv,sys
from math import sin,cos,hypot,radians,sqrt
from pathlib import Path
from itertools import product
from scipy.optimize import linprog
import numpy as np
s=Path(sys.argv[1])if len(sys.argv)>1 else Path('../S53/studies/s53')
def rows(f):return list(csv.DictReader((s/'out'/(f+'.csv')).open()))
p,=[i for i in rows('mass')if (i['pose'],float(i['unit']),int(i['extra']),i['case'])==('park_test',5,0,'placed')]
r,=[i for i in rows('active')if tuple(float(i[k]) for k in ['rise','gap','yaw','u'])==(6.35,31.75,-1.,-201.)]
W,x,y,z,R,rx=(float(p[k])for k in ['kg','x','y','z','rocking','rx'])
W*=9.80665;R*=9.80665
# LF, RF, LB, RB, center nose. Subscripts x/y relative to floor datum.
X=np.array([176.,176.,-202.,-202.,182.]);Y=np.array([236.,-236.,236.,-236.,-5.])
I=np.eye(10);V=I[:5];U=I[5:];L=[0,2]
q=radians(-1.)
distance=201.-X*cos(q)+Y*sin(q)
rad=np.array([70.,70.,70.,70.,50.])
left=np.maximum(31.75-distance,0)
right=np.maximum(distance,0)
approach=np.sqrt(np.maximum(0,rad**2-left**2))-rad
lip=6.35+np.sqrt(np.maximum(0,rad**2-right**2))-rad
pick=lip>approach
assert list(pick)==[True,True,False,False,True]
h=np.maximum(approach,lip)-np.array([0.,0.,0.,0.,1.5])
B=np.c_[np.ones(5),X,Y,(X+45)*[1,0,1,0,0]]
on=[0,2,3,4]
c=np.linalg.solve(B[on],h[on]);gap=B@c-h
load=np.linalg.solve(B[on].T,[W,W*x,W*y,R*(rx+45)])
assert np.min(load)>0 and abs(float(r['gRF'])-gap[1])<1e-6
assert abs(float(r['nose'])-load[-1])<1e-6
print('height-only replay, RF lift mm %.6f, nose N %.6f'%(gap[1],load[-1]))
C=np.sqrt(1-(np.where(pick,right,0)/rad)**2)
S=np.where(pick,right,0)/rad
Xc=X+S*rad;Z=6.35*pick
N=C[:,None]*V-S[:,None]*U
F=S[:,None]*V+C[:,None]*U
cap=7.6*.167*(7360/247)*.65/.07
def feasible(mu,dr,tau=0,yaw=True,load_shift=0.,mode=0):
 # At an undriven freely rolling nose, tangent is zero. No contact at RF.
 A=[V.sum(0),U.sum(0),Y@V,Xc@V-Z@U,((Xc+45)[:,None]*V-(Z-47)[:,None]*U)[L].sum(0),U[1],V[1],F[-1]]
 b=[W,dr*W,W*y,W*(x-z*dr+load_shift),R*(rx+45)+1000*tau,0,0,0]
 if yaw:A.append(Y@U);b.append(dr*W*y)
 # Allow signed traction distributed arbitrarily, including reverse braking on an individual wheel.
 return linprog(mode*(Y@U), np.vstack([-N,1.5*F-mu*N,-1.5*F-mu*N,1.5*F,-1.5*F]),
  np.r_[np.zeros(15),np.full(10,cap)],np.array(A),np.array(b),bounds=(None,None),method='highs')
print('nose horizontal resistance N per N vertical',round(S[-1]/C[-1],5))
for d in [0,.03,.07]:
 for yaw in [False,True]:
  for t in [-2,0,2]:
   a,b=0.,2.
   assert feasible(b,d,t,yaw).success
   for i in range(24):
    mid=(a+b)/2
    if feasible(mid,d,t,yaw).success:b=mid
    else:a=mid
   m=feasible(b+1.e-6,d,t,yaw).x
   print('equivalent resistance %.2f yaw %d pivot %+d, minimum grip %.5f, nose vertical %.2f resisting %.2f'%(d,yaw,t,b,m[4],-m[9]))
for t in [-2,0,2]:
 interval=[(Y@U@feasible(.6,.07,t,False,mode=a).x-.07*W*y)/1000 for a in (1,-1)]
 assert np.prod(interval)>0
 print('pivot %+d, residual yaw moment range at grip .60 and .07 equivalent N m [%.3f, %.3f]'%(t,*interval))
print('Planar sensitivity only. No grip credit for caster drag, edge radius, deflection or control.')

