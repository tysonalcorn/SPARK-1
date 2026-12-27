# SPDX-License-Identifier: MIT
"""Probe combined offsets omitted by the independent service sweeps. Optional CadQuery 2.7."""
from pathlib import Path
import sys,hashlib,io
from zipfile import ZipFile
from itertools import product
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='3b36a52306abe9d99c05eda0a2c08c08996ba096f299ff05ab58edf9919337ff'
with ZipFile(io.BytesIO(raw))as f:
    n=f.read('order.txt').decode().splitlines()
    a=dict(zip(n,cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids(),strict=True))
def volume(p,q):return sum(abs(i.Volume())for i in p.intersect(q).Solids())
def seat(t,dy,ang,z):
    s=1 if t[0]=='L' else -1
    x=176 if t[1]=='F' else -198
    tire=a[t+'_wheel'].rotate((x,s*241.5,75),(x+1,s*241.5,75),s*ang).translate((0,s*dy,-z))
    return volume(tire,a[t+'_shield'])
for y,ang in [(2.2,0),(1.45,-.5),(1.45,-1.5),(2.2,-.5)]:
    # Four identical interfaces. Replay RF over every stage and all stations at endpoints.
    zs=[0,.5,1,2,5,10,20,35,52,75,100,130,155,180]
    v=[seat('RF',y,ang,z) for z in zs]
    count=sum(t>.001 for t in v)
    witness=[round(seat(side,y,ang,0),6)for side in ('LF','LB','RF','RB')]
    print('outboard mm, roll deg',y,ang,'RF tire/shield collisions of 14',count,'initial volume mm3 LF LB RF RB',witness)
    if not ang or (ang==-.5 and y==1.45):assert count==0
    if y==2.2 and ang==-.5:assert min(witness)>0
def limit(y):
    lo,hi=0,2
    for j in range(13):
        m=(lo+hi)/2
        if seat('RF',y,-m,0)>.001:hi=m
        else:lo=m
    return (round(lo,5),round(hi,5))
for y in [1.45,2.2]:
    print('RF initial outward offset',y,'bracket on first negative roll magnitude at 0.001 mm3',limit(y))
print('Local geometric conflicts only. Hand support, shock, cables and all other pairs remain open.')

