# SPDX-License-Identifier: MIT
"""Ideal commanded braking after a single contact loss. No reliance on integrated static brake."""
import sys,contextlib,io,itertools
with contextlib.redirect_stdout(io.StringIO()):
 from stop65 import ground,vertical,M,case,rows
# At each query remake rigid contact, then clip independently modulated wheel forces
# to their axle torque and adhesion limits. Evaluate interval of attainable yaw moments.
p,planes=ground('option',6)
def states(posture,rate):
 kg,x,y,z=M['option',posture]
 W=kg*9.80665
 states=[]
 for k,dx,dy,ax,ay in case:
  if ay or not ax:continue
  t=vertical(p,planes[k],W,x+dx,y+dy,z,(-1 if ax<0 else 1)*rate,0)
  assert t is not None
  states.append((W*rate,y+dy,t[1]))
 return states
def clear(s,grip,road,aux):
 target,y,loads=s
 caps=sorted((b-y,min(N*(grip if b<0 else .6),road/.075 if i<4 else aux/.05)/1.5)for i,((a,b),N)in enumerate(zip(p,loads))if N>0)
 if sum(t for _,t in caps)<target-1e-7:return False
 def side(seq):
  z=0;f=target
  for y,t in seq:
   q=min(f,t);z+=y*q;f-=q
  return z
 return side(caps)<1e-6 and side(caps[::-1])> -1e-6
for posture in ('reach','sizing'):
 q=states(posture,.10)
 assert len(q)==72
 for grip in [.6,.25,.08]:
  if all(clear(s,grip,12,100)for s in q):
   low=0.;high=100.
   for _ in range(24):
    mid=(low+high)/2
    if all(clear(s,grip,12,mid)for s in q):high=mid
    else:low=mid
   print(posture,'grip',grip,'minimum auxiliary torque with 12 Nm available',round(high,4))
  for tq in (0,2.5,4,5,100):
   # Inverse threshold at .10g. 100 denotes effectively uncapped for this load.
   n=sum(clear(s,grip,100,tq) for s in q)
   req='infeasible'
   if n==len(q):
    low=0;high=100
    for _ in range(25):
     test=(low+high)/2
     if all(clear(s,grip,test,tq)for s in q): high=test
     else:low=test
    req=f'{high:.3f}'
   print(posture,'mu right',grip,'aux Nm',tq,'ideal passes',n,'of 72, minimum controllable road Nm to pass all',req)
print('Study of independent command envelopes only. No torque under drive, shaft, power or control loss has been established.')
