# SPDX-License-Identifier: MIT
"""Compare standoff for nominal crossing with the extra catch demand it introduces."""
from math import sqrt, hypot
from pathlib import Path
import csv,sys,contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
 from stop65 import ground,vertical,M,case,rows
def floor(x,r,h,gap):
 l=max(x+gap/2,0.)
 rgt=max(gap/2-x,0.)
 return max(sqrt(r*r-l*l) if l<=r else -1e5,h+sqrt(r*r-rgt*rgt) if rgt<=r else -1e5)
def sample(s,r,h,gap):
 # solve for pitch sine directly, fore/aft contact separation 374 mm
 a=0.
 for _ in range(10):
  half=187*sqrt(1-a*a)
  upper=floor(s+half,r,h,gap);lower=floor(s-half,r,h,gap)
  a=(upper-lower)/374
 assert abs(floor(s+187*sqrt(1-a*a),r,h,gap)-upper)<1e-7
 return s,a,sqrt(1-a*a),.5*(upper+lower)
def clear(q,x,gap,h,distance):
 s,si,co,z=q
 return z+x*si+(distance-25)*co-floor(s+x*co-(distance-25)*si,50,h,gap)
def sweep(states,d,g,h):
 return [min(clear(q,x*d,g,h,6) for q in states)for x in (80,-80)]
def need(states,g,h):
 low,high=0.,16.
 for _ in range(22):
  trial=(low+high)*.5
  if min(clear(q,x,g,h,trial)for q in states for x in (80,-80))<0:low=trial
  else:high=trial
 return high
worst={}
for r in rows('terrain'):
 d,h,g,b=[float(r[k])for k in ('heading','level','gap','tire_reduction')]
 states=[sample(i/2,75-b,h,g)for i in range(-540,541)]
 margin=sweep(states,d,g,h)
 for i,s in enumerate(('front_aux','rear_aux')):
  assert abs(margin[i]-float(r[s]))<1e-5,(margin,r)
 if g==31.75 and abs(h)>0 and d==1:
  rise=need(states,g,h)
  print('rise, radius loss, gap to just clear mm',h,b,round(rise,4),'remaining at design gap',round(min(margin),4))
  worst[abs(h),b]=max(rise,worst.get((abs(h),b),0.))
print('Necessary geometric benchmarks only. No reserve, no new hardware or brake credit.')
m,x,y,z=M['option','sizing'];W=m*9.80665
for gap in [6,8,worst[12.7,0],worst[12.7,2]]:
 p,planes=ground('option',gap)
 a=[vertical(p,planes[k],W,x+dx,y+dy,z,ax,ay)for k,dx,dy,ax,ay in case]
 assert all(a)
 for travel in (.5,1,2):
  f=max(t[0]+W*t[2]/travel for t in a)
  if gap in [6,8]:
   old=next(i for i in rows('bearing')if float(i['gap'])==gap and float(i['stop_mm'])==travel)
   assert abs(float(old['avg_N'])-f)<1e-5
  reaction=f*66/98.5
  print('gap stroke mean_N outboard_N C0/mean C0/linear_peak',round(gap,4),travel,round(f,2),round(reaction,2),round(6550/reaction,3),round(6550/reaction/2,3))

