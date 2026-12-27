# SPDX-License-Identifier: MIT
"""One missing support and one missing rail at a time. Pure signed vertical reactions."""
from pathlib import Path
from math import cos,sin,radians
from itertools import product
import sys,csv
with (Path(sys.argv[1])/'reaction51.csv').open()as f:
 ref={(i['group'],i['case']):i for i in csv.DictReader(f)}
def area(a,b,c):
 return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
W=10*2*9.80665
x,y=86*cos(radians(70)),86*sin(radians(70))
for name,l,b,h in [('roof',x,y,185),('posts',90.5,y,197.7),('feet',90.5,132,559.65)]:
 corners=list(product([-l,l],[-b,b]))
 row=ref[name,'one']
 out=[]
 for j in range(4):
  a,c,d=corners[:j]+corners[j+1:]
  for q in map(radians,range(0,360,10)):
   t=(-33+10*h*cos(q)/W,5+10*h*sin(q)/W)
   den=area(a,c,d)
   f=[W*v/den for v in [area(t,c,d),area(a,t,d),area(a,c,t)]]
   assert abs(sum(f)-W)<1e-8
   out.append(f)
 assert len(out)==int(row['full_rank'])==144
 lo,hi=min(min(x) for x in out),max(max(x) for x in out)
 assert abs(lo-float(row['minN']))<1e-7 and abs(hi-float(row['maxN']))<1e-7
 # Remaining rail has all contacts at y = +/-b, and the CG demand never reaches it.
 assert 5+10*h/W<b and int(ref[name,'rail']['full_rank'])==0
 print(f"{name}: one missing, {sum(min(r)<0 for r in out)}/144 require tension. {lo:.3f} to {hi:.3f} N.")
 print("Neither remaining rail alone can balance the 36 directions under this point-reaction model.")
print("2g on 10 kg plus 10 N lateral. No bolt, frame, transfer, support or foundation rating inferred.")
