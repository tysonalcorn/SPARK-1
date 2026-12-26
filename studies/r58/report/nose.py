"""Sill sensitivity at the front safety wheel only. Slopes in vehicle mm. No machine operation."""
from math import sqrt,cos,sin,radians
from pathlib import Path
import csv,sys
def rise(r,t):
 a=max(0,t+31.75);b=max(0,-t)
 return max(sqrt(max(0,r*r-a*a)),6.35+sqrt(max(0,r*r-b*b)))-r
def lowest(side,angle,front_half=0,nose_half=0,pitch=.125):
 ca,sa=cos(radians(angle)),sin(radians(angle))
 def offset(x,y,l):return x*ca-y*sa+abs(sa)*l
 l=offset(176,236,front_half);r=offset(176,-236,front_half);n=offset(182,-5,nose_half)
 k=offset(-202,236,front_half);j=offset(-202,-236,front_half)
 def margin(d):
  # Left beam connects to chassis at x=-45.
  # Rear rocker uses unloaded front pair as the cross-slope datum.
  a=rise(70,d+l);b=rise(70,d+r)
  c=rise(70,d+k);e=rise(70,d+j)
  if side:
   chassis=b+(b-e)*6/378+((a-b)*157+(c-e)*221)/378*231/472
  else:
   chassis=(a*231+b*241)/472+6/378*((a-c)*202+(b-e)*270)/472
  return 1.5+chassis-rise(50,d+n)
 return min(margin(i*pitch)for x in [-1,1] for i in range(round((x*190-75)/pitch),round((x*190+75)/pitch)))
def onset(side,direction,front_half,nose_half):
 a,b=0,5
 if lowest(side,direction*b,front_half,nose_half,.025)>0:return '>5'
 for _ in range(15):
  mid=(a+b)/2
  if lowest(side,direction*mid,front_half,nose_half,.025)>0:a=mid
  else:b=mid
 return round(b,4)
s,g=map(Path,sys.argv[1:3] if len(sys.argv)>1 else ('../S53/studies/s53','../G55/studies/g55'))
for side in [True,False]:
 tbl=s/'out/seam.csv' if side else g/'results/transitions.csv'
 print('S53' if side else 'G55')
 for r in csv.DictReader(tbl.open()):
  if r.get('mode','rear')!='rear' or float(r.get('h',r.get('rise')))!=6.35 or float(r.get('g',r.get('gap')))!=31.75:continue
  a=float(r['yaw'])
  if abs(a)>5:continue
  gap=lowest(side,a,0,0,.25 if side else .125)
  assert abs(gap-float(r.get('nose',r.get('first'))))<1e-5,(gap,r)
  print('deg',int(a),'source / fine / nose edge / all edges mm',*[round(i,5)for i in (gap,lowest(side,a,0,0,.01),lowest(side,a,0,20,.01),lowest(side,a,22,20,.01))])
 for fm,nm in [(0,0),(0,20),(22,20)]:
  print('effective half widths drive/nose',fm,nm,'negative and positive absolute contact transition deg',*[onset(side,d,fm,nm)for d in [-1,1]])
print('Wheel compression, roller reaction and oblique scrub unknown. These are contact events, not operating angles.')

