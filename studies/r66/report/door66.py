# SPDX-License-Identifier: MIT
"""G63 travel. Positive lateral offset from portal midpoint is away from the arm.
Cross a fixed doorway on a straight heading. No sideways chassis motion assumed.
All lengths in mm. Inputs from band66.csv, extracted by cad66.py.
"""
from math import cos,sin,tan,radians,sqrt,hypot
from pathlib import Path
import csv
with Path(__file__).with_name('band66.csv').open() as f:
 rows={int(r['degree']):r for r in csv.DictReader(f)}
r=rows[0]
R,L,Rh,Lh=[abs(float(r[k])) for k in ('right_min','left_max','arm_slice','other_slice')]
D=float(rows[90]['left_max'])-float(rows[90]['right_min'])
assert [R,L,Rh,Lh,D]==[346.7,283,345.29,172.98055,630]
print('stowed R,L,depth',R,L,D,'center offset',round((R-L)/2,3))
def clearance(width,opening,hinge,projection=100,err=0.,track=0.,added=0.):
 # Guard either sign of heading error with the worst lateral sweep at each point.
 # At world x a vehicle strip projects to y=y0+x tan(a)+body_y/cos(a).
 # Upper band uses whole bodies intersecting 905..925 in Z.
 theta=radians(opening)
 T=22.225
 length=width+T+10
 c=cos(radians(err));s=tan(radians(err))
 # Rectangular door. Stop at x=0 opposite hinge. Handle tip 64 from free edge.
 def edge(d,k):
  x=d*sin(theta)-k*cos(theta)
  return d*cos(theta)+k*sin(theta)-T+abs(x)*s
 leaf=max(edge(d,t)for d in (0,length)for t in (-T,T))
 knob=max(edge(length-64,t) for t in (T,T+projection))
 def limit(side,body,band):
  wall=(body+added)/c
  if side!=hinge:return wall
  return max(wall+leaf,band/c+knob)
 lo=limit('R',R,Rh)-width/2+track
 hi=width/2-limit('L',L,Lh)-track
 return lo,hi,(hi-lo)/2
print('aperture opening hinge projection heading_deg track_error lower_offset upper_offset optimized_side_reserve')
for w in (812.8,914.4):
 for angle in (90,88,85):
  for hinge in ('R','L'):
   for p,e,t in ((0,0,0),(100,0,0),(100,2,20)):
    a,b,m=clearance(w,angle,hinge,p,e,t)
    print(w,angle,hinge,p,e,t,*[round(k,3)for k in (a,b,m)])
assert abs(clearance(812.8,90,'R',0)[2]-91.55)<1e-6
assert clearance(812.8,90,'R')[0]>38 and clearance(812.8,88,'R',100,2,20)[2]<0
print('26..28 inch sensitivity, symmetric pod-only growth, no housing credit, 812.8 wide at 90 degrees')
for n in (629.7,660.4,685.8,711.2):
 print(n,*(round(clearance(812.8,90,h,100,2,20,(n-629.7)/2)[2],3)for h in ('R','L')))
print('minimum plane transit at 60 mm/s',D/60,'s. Time for hypothetical 90 to 88 degree sweep',round(2*5/78,3),'s')
for lever in (700,775,850):
 print('90 degree lever arc, radius',lever,'endpoint chord',round(hypot(lever,lever),3),'least reach stationary, no obstacles',round(lever/sqrt(2),3),'minimum lateral span',round(lever*(1-1/sqrt(2)),3))

