# SPDX-License-Identifier: MIT
"""S68 endpoint and unilateral force checks. No contact after power loss is credited."""
import math as m
from pathlib import Path
import csv,sys
root=Path(sys.argv[1])
def read(file):
 with (root/(file+'.csv')).open()as f:return list(csv.DictReader(f))
def check(n,v):assert abs(float(n)-v)<1.e-6,(n,v)
def tag(r):return tuple(float(r[k])for k in ['width','left_sign','push_sign','heading'])
def stage(key):
 W,s,d,b=key
 # Global shoulder displacement along the route, plus hinge-normal distance at 90 deg.
 L=W+19.2
 mid=31.85*b-51.25*s
 j=(W+22)/2
 x0=-(315+33*b)-12.6*b
 x1=(315-33*b)+25+(m.hypot(L,102.5)if d>0 else 102.5)-12.6*b
 return L,x0,x1,j-s*(mid-263*b),15.318*L
reach={}
for t in read('hardware'):
 k=tag(t);w,s,d,b=k
 L,x0,x1,sep,moment=stage(k)
 radius=L-145 if t['grip']=='lever' else .69*L
 length=m.hypot(radius*d-(x0 if t['gate']=='entry'else x1),sep-90*d,float(t['height'])-930)
 check(t['reach_mm'],length)
 reach.setdefault((k,t['grip'],t['height']),[]).append(length)
assert len(reach)==80 and all(len(r)==2 and max(r)>820 for r in reach.values())
print('All 80 fixed hardware schedules fail at one or both endpoints even granting a 200 mm tool. Best shortfall %.3f mm.'%(min(map(max,reach.values()))-820))
# Re-enumerate a horizontal end segment at the wrist. For a given radius and angle,
# the wrist workspace projects to a single interval on the straight route, since |dz|=170>10.
# Cover sample points by union, test the minimum peak allowed yaw at the same stations.
def check_path(row):
 w,s,d,b=k=tag(row)
 L,x0,x1,sep,M=stage(k)
 test=min(max(v)for (t,_,_),v in reach.items()if t==k)
 R=float(row['radius'])
 check(row['best_shortfall_mm'],test-620-R)
 Y=sep-22
 best=[m.inf]*101
 a0=M/40
 step=(x1-x0)/100
 for j in range(81):
  rad=a0+(L-30-a0)*j/80
  force=M/rad
  for angle in range(-88,89,2):
   inline=R*m.sin(m.radians(angle)); normal=R*m.cos(m.radians(angle))
   if normal<35 or abs(inline)*force>5000:continue
   rem=620**2-170**2-(Y-normal)**2
   if rem<0:continue
   offset=d*rad-inline-x0
   a=max(0,m.ceil((offset-m.sqrt(rem))/step));z=min(100,m.floor((offset+m.sqrt(rem))/step))
   for i in range(a,z+1):
    best[i]=min(best[i],force*abs(d*rad-x0-i*step)/1000)
 used=[v for v in best if m.isfinite(v)]
 assert len(used)==int(row['point_stations_of101']),(k,len(used))
 check(row['yaw_Nm_sampled'],max(used,default=0))
 return len(used)==101
rows=read('radii')
good=[r for r in rows if check_path(r)]
print('48 radius grids verified. At 181.5 mm: %d push, %d pull grids have all 101 point solutions.'%tuple(sum(float(r['radius'])==181.5 and tag(r)[2]==d for r in good)for d in [1,-1]))
# Can the wrist stay collinear with a yawing but otherwise planar arm? At entry, even
# unrestricted pitch cannot reduce total transverse moment below that of horizontal
# alignment. More extension along the panel lowers the bound monotonically because
# M/r decreases faster than (r-x0)/hypot(r-x0,Y) grows for x0<0.
for row in good:
 if float(row['radius'])!=181.5:continue
 w,s,d,b=k=tag(row);assert d==1 and s==-b
 L,x0,x1,sep,M=stage(k);R=181.5;Y=sep-22
 # Sphere bound on reach is optimistic for a pitched tool. Separate horizontal case below.
 horizontal=m.sqrt((m.sqrt(620**2-170**2)+R)**2-Y**2)
 span=m.sqrt((620+R)**2-170**2-Y**2)
 r=min(span+x0,L-30)
 min_wrist=M/r*R*span/m.hypot(span,Y)/1000
 min_yaw=M/r*span/1000
 # If the distal segment stays in the same vertical plane, the two limiting orientations
 # are the azimuth to the contact point and its reverse, both giving this moment bound.
 print('Push %.1f heading %+d. Entry shoulder at least %.3f Nm. Planar wrist transverse at least %.3f Nm. Horizontal migration at least %.3f mm.'%(w,b,min_yaw,min_wrist,max(0,x1-x0-2*horizontal)))
strike=[]
for t in read('return'):
 w,s,d,b=tag(t)
 # Y of the rail witness relative to same-side jamb at x=0
 rho=(w+22)/2+51.25-s*b*31.85-264
 a=m.degrees(m.asin(22/rho))
 time=5+(12-a)/8 if a<12 else (90-a)/15.6
 check(t['strike_by_s'],time);strike.append(time)
print('All %d hinge-plane stops have a rail witness by %.4f to %.4f s. Contact can be earlier.'%(len(strike),min(strike),max(strike)))
print('No continuous trajectory, latch control, hold, sliding friction, guarded passage or fault recovery inferred.')

