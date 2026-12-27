# SPDX-License-Identifier: MIT
"""Independent rigid gauge checks, millimeters. No rating assigned."""
from pathlib import Path
import csv, math as m,sys
import cadquery as cq
root=Path(sys.argv[1])
d=list(csv.DictReader((root/'side49.csv').open()))
s=cq.importers.importStep(str(root/'side49.step')).solids().vals()
assert len(s)==len(d)==58
v={}
for a,b in zip(d,s):
 assert b.isValid() and abs(float(a['mm3'])-b.Volume())<0.001
 v[a['id']]=b
def bounds(k):
 b=v[k].BoundingBox()
 return [(lo+hi)/2 for lo,hi in [(b.xmin,b.xmax),(b.ymin,b.ymax),(b.zmin,b.zmax)]]
y=v['yoke']
for part,dirn in [('longshaft',(0,0,-1)),('thrust',(0,0,1)),('longshaft',(0,-1,0)),('longshaft',(1,0,0))]:
 def hit(x):return v[part].translate(tuple(x*j for j in dirn)).intersect(y).Volume()
 assert hit(.999)<1e-7 and hit(1.001)>.0001
 print(f'{part} vs yoke {dirn} first overlap bracketed 0.999 to 1.001 mm')
assert v['HTD80'].translate((0,-1.25,0)).intersect(v['BFK04']).Volume()<1e-7
sep=abs(bounds('HTD80')[1]-bounds('HTD20')[1])
zlo,zhi=bounds('688_0')[2],bounds('688_1')[2]
h=bounds('brakeBelt')[2]-zhi; pitch=3
assert abs(sep-88.311259)<.00001 and abs(h-22)<1e-4 and abs(zhi-zlo-7)<1e-4
print(f'58 valid bodies. Belt centers {sep:.4f} mm, bearing centers {zhi-zlo:.1f} mm, overhang {h:.1f} mm')
# Minimal possible resultant occurs at zero slack tension since both spans point toward the other wheel.
r=20*pitch/(2*m.pi)
t=2*1000/r
k=1+h/(zhi-zlo)
sine=3*r/sep
def top(pre):return k*m.hypot(t*sine,2*pre*m.sqrt(1-sine**2))
assert 860<top(t/2)<875 and 900<top(110)<911.5
print(f'2 Nm, pitch radius {r:.4f} mm. Top bearing at zero slack tension {top(t/2):.2f} N, at 110 N pretension {top(110):.2f} N vs 710 N reference')
print(f'Optimistic brake torque at 710 N without residual tension or factor {710*r/(1000*k):.4f} Nm')
# Open belt path length change with the entire output displaced toward the small pulley.
def path(x):
 a=m.asin(3*r/x)
 return 2*m.sqrt(x*x-(3*r)**2)+5*m.pi*r+6*a*r
assert abs(path(sep)-336)<1e-4
print(f'1 mm center approach frees {path(sep)-path(sep-1):.5f} mm belt path. Lost motion also depends on pretension and stiffness.')

