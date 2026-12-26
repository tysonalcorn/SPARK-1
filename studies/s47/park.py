# SPDX-License-Identifier: MIT
"""Rigid Y-axis clocking sensitivity. Exclude the comparison of rotating bolt vs fixed one-piece joint placeholder. No motion."""
from common import *
from math import hypot
rows=[];nearby=[];ids=[]
for state in ('S47-lower-study','S47-wide-D52'):
 A=load((out/(state+'.zip')).read_bytes())
 B={k:bbox(v)for k,v in A.items()}
 moving={k for k in A if k.startswith(('G23_bridge','G28_E_','G28_W_','G28_F_','G28_P_','G44_','G46_channel','G46_output','G46_hi','G46_lo','V25_','bezel_arm','bezel_bar','trim_forearm'))}
 print('chain',state,len(moving),flush=True)
 for k in sorted(moving):ids.append((state,k))
 # Positive rotates forward jaw down. Assess alternative parked registration, not a transition.
 def turn(a,d):return a.rotate((-12.6,0,930),(-12.6,1,930),d)
 for d in (1,0,-1,-2,-3,-4,-5,-6):
  vol=common(turn(A['G46_lo'],d),A['S25_sleeve'])
  near_count=0
  hit=[];mins=[(1e4,'','')]*3
  for k in sorted(moving):
   a=turn(A[k],d);b=bbox(a)
   for j,t in A.items():
    if j in moving or j in ('D24_exclusion','S25_dummy')or not near(b,B[j],3): continue
    if j=='G46_HJ2_90' and (k.startswith('G46_output') or k=='G46_channel'):continue
    near_count+=1
    dst=a.distance(t)
    q=common(a,t)if dst<1e-5 else 0
    if q>.001:hit.append((k,j,round(q,4)))
    x=0 if j in ('H27_key','H27_nest','S25_sleeve','S25_tail','S25_line','S46_return','S25_saddle','S46_apron') else (1 if j.startswith(('R9','G46_','G28_R'))else 2)
    mins[x]=min(mins[x],(dst,k,j))
    nearby.append([state,d,k,j,dst,q,x,0])
  print(state,d,vol,near_count,len(hit),hit[:3],mins[0],flush=True)
  rows.append([state,d,vol,near_count,len(hit),*[' '.join(map(str,i)) if i[0]<1e4 else '>3'for i in mins],0])
wr('park-set','state id',ids);wr('park-pairs','state degrees moving stationary gap_mm common_mm3 group release',nearby);wr('park-angle','state degrees jaw_sleeve_mm3 tested hits closest_park closest_frame closest_other release',rows)

