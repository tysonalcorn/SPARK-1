"""Static corner-loss witness at a level signed step. SciPy/NumPy. One assigned support posture, not a trajectory."""
import numpy as np
import math
from scipy.optimize import linprog
from pathlib import Path
import csv,sys
def load(n):
 return list(csv.DictReader(open(n)))
s,g=map(Path,sys.argv[1:])
ss=next(r for r in load(s/'mass.csv') if r['kg_per_drive']=='5' and r['pose']=='park_test')
gg=next(r for r in load(g/'lift_vehicle.csv')if r['head']=='L32'and r['pose']=='park_test')
def witness(name,t,angle):
 S=(name=='S54')
 W,x,y,z,m,bx,bz=map(float,(t[k]for k in ('kg','x','y','z',*(['beam','bx','bz']if S else['moving','rx','rz']))))
 xw=np.array([176,176,-202,-202,182 if S else 181,-206,58,58])
 yw=np.array([236,-236,236,-236,-5,-5,198,-198])
 left=np.array([1,0,1,0,0,0,0,0])
 K=np.array([np.ones(8),xw,yw,(xw+45)*left,np.eye(8)[4],np.eye(8)[5]])
 mass=np.array([9.80665*sum(float(t['kg'])for t in load(s/'delta.csv')if t['group']=='slider' and t['id'].startswith(a))if S else 0 for a in 'FR'])
 # Linearized vertical geometry, u=-150 relative to low sill edge. Rolling faces wholly flat.
 zground=np.array([-12.7,-12.7,0,0,-12.7,0,0,0])
 clearance=np.array([0,0,0,0,1.5 if S else 4,3.5,5 if S else 5.75,5 if S else 5.75])
 M=W*9.80665;B=m*9.80665
 c=np.r_[M,M*x,M*y,B*(bx+45),mass]
 stop=math.radians(angle)
 a=linprog(c,-K.T,clearance-zground,bounds=[(None,None)]*3+[(-stop,stop),(0.,4.6 if S else 0.),(0.,2.1 if S else 0.)],method='highs')
 assert a.success
 gap=K.T@a.x+clearance-zground
 print(name,angle,'nominal static gaps mm',np.round(gap,3),'pitch/rocker deg',np.round(np.degrees(a.x[[1,3]]),4))
 print('normal N',np.round(-a.ineqlin.marginals,2))
 # Any net braking at RB alone also needs lateral yaw reaction. Other contacts must be frictionless along travel.
 if list(np.where(gap<.00001)[0])!=[3,6,7]:
    print('different support topology, no RB-only result');return
 # Optimistic lateral forces, free to split along the common line joining passive rollers. Both contacts above gap.
 for offset in (0.,):
  for grade,dec in [(0.,.05),(.02,0.),(.02,.05)]:
   n=M/math.hypot(1,grade);d=grade+dec*math.hypot(1,grade)
   # High plane reference, no resisting rolling drag. Pitch and roll lever arms are first order as in the pose.
   fx=n*d
   yaw=fx*(y+236)
   fy=yaw/260
   rb=n*(58-x-offset-d*z)/260
   ls=n-rb
   skew=(n*y+236*rb)/198
   assert min(rb,ls+skew,ls-skew)>0
   if dec>0 and grade>.01:
      lo,hi=0.,fx
      for _ in range(44):
        u=(lo+hi)*.5
        if 1.5*math.hypot(u,(236*u+y*fx)/260)<=.6*rb:lo=u
        else:hi=u
      print('minimum additional centerline longitudinal restraint with lateral yaw support %.2f N'%(fx-lo))
   print('dx %g grade %.2f stop %.2fg Nrb %.2f Fx %.2f yaw %.2f Nm Fy %.2f min_mu_RB %.3f min_mu_idlers %.3f'%(offset,grade,dec,rb,fx,yaw/1000,fy,1.5*math.hypot(fx,fy)/rb,1.5*abs(fy)/ls))
for tag,t in [('S54',ss),('G56raised',gg)]:
 for angle in (1.10,1.20):witness(tag,t,angle)
