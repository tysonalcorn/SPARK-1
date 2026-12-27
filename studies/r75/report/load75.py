# SPDX-License-Identifier: MIT
"""Static equilibrium with unilateral reaction at each receiver pad.
Ideal minimum peak vs nonnegative equal-spring solution. No handling clearance or load rating."""
import csv,sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.optimize import linprog
def read(name):
 with (Path(sys.argv[1])/(name+'.csv')).open()as f:return list(csv.DictReader(f))
p=[(x,y) for y in (172.4,-172.4) for x in (78,106,-78,-106)]
plans=read('planning')
W=float(plans[-1]['kg'])
assert abs(W-142.19552123)<1e-6
groups=defaultdict(list)
peaks=[]
roll=[]
base=[]
def solve(pads,w,x,y):
 A=np.array([(1,xx,yy)for xx,yy in pads],float).T
 b=w*np.array([1,x,y])
 n=len(pads)
 # Change of variables r_i = Rmax - slack_i.
 cost=np.r_[np.zeros(n),1]
 lp=linprog(cost,A_eq=np.c_[-A,A.sum(1)],b_eq=b,A_ub=np.c_[np.eye(n),-np.ones(n)],b_ub=np.zeros(n),method='highs')
 if not lp.success:
  assert lp.status==2
  return None,False,None
 minimum=np.linalg.lstsq(A,b,rcond=None)[0]
 # Recalculate with any unloaded pads off their seats, not pulling on the frame.
 ind=np.ones(n,dtype=bool)
 for step in range(20):
  G=A[:,ind]
  u=np.linalg.lstsq(G @ G.T,b,rcond=None)[0]
  f=A.T @ u
  if np.all((f>1e-7)==ind):break
  ind=f>1e-7
 else:raise ValueError('contact set')
 assert np.max(np.abs(A @ np.maximum(f,0)-b))<1e-5
 return lp.fun,bool(min(minimum)>0),max(f)
for r in read('detached'):
 k=r['loss']
 category=k.rstrip('0123456789')
 i=int(k[-1]) if k!='intact' else -1
 drop={'intact':[], 'end':[2*i,2*i+1], 'post':[i], 'side':list(range(4*i,4*i+4))}[category]
 pads=[x for j,x in enumerate(p)if j not in drop]
 m,x,y=[float(r[j])for j in ('kg','x','y')]
 w=m*9.80665
 assert abs(m-W+(0 if r['removed']=='park' else 3.85))<1e-6
 if k=='intact' and r['removed']=='park':base.append((x,y))
 t,clamped,spring=solve(pads,w,x,y)
 if category=='side':
  a=w*abs(y-pads[0][1])/1000
  assert abs(a-float(r['common_side_roll_Nm']))<1e-5
  roll.append(a)
 assert bool(int(r['LP']))==(t is not None)
 if t is not None:
  assert abs(t-float(r['best_peak_N']))<1e-5,(r,t)
  assert clamped==bool(int(r['all_loaded_equal_springs']))
  if category=='post':peaks.append((t,spring,clamped))
 groups[category].append([int(t is not None),int(clamped)])
for a in ('intact','post','end','side'):
 n=len(groups[a]);g,e=np.sum(groups[a],axis=0)
 print(f"{a}: {g}/{n} compressive solutions, {e}/{n} all remaining springs loaded")
assert abs(np.ptp(np.array(base)[:,0])/2-24-30*(1100-120)/(W*9.80665))<1e-6
print('Single post loss: worst minimum peak %.2f N. Worst equal-spring peak with lift-off %.2f N.'%(max(t for t,s,c in peaks),max(s for t,s,c in peaks)))
print('Single post loss: largest equal-spring excess over optimum %.2f N.'%max(s-t for t,s,c in peaks))
print('Common side: up to %.3f Nm about the surviving pad row.'%max(roll))
print('Rigid frame, equal pad stiffness where engaged. No impact, side load capacity or independent foundation credit.')
