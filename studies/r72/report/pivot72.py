# SPDX-License-Identifier: MIT
"""Independent rigid fit witnesses for the G71 rocker. Receiver subset only."""
import csv,math,sys
from pathlib import Path
import cadquery as cq
p=Path(sys.argv[1])
with (p/'receiver.csv').open()as f:rows=list(csv.DictReader(f))
solids=cq.importers.importStep(str(p/'receiver.step')).solids().vals()
assert len(rows)==len(solids)==81
body={q['id']:s for s,q in zip(solids,rows)}
assert len(body)==81
for s,q in zip(solids,rows):
    assert s.isValid() and abs(s.Volume()-float(q['mm3']))<1.e-3
    a=s.BoundingBox()
    assert max(abs(float(r)-v)for r,v in zip(q['extents'].split(),(a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax)))<1.e-4
def clash(a,b):
    return sum(s.Volume() for s in a.intersect(b).Solids())
print('Receiver entities, dimensions and volumes verified for 81 solids.')
# Actual diametral clearance ends at either side of this chord-driven stop.
for sign in (-1,1):
    moving=body['equalizer'].rotate((-198,0,171),(-197,0,171),2*sign)
    pin=body['catch1']
    y,z=61,-10
    a=math.radians(2*sign)
    u,v=y*(1-math.cos(a))+z*math.sin(a),z*(1-math.cos(a))-y*math.sin(a)
    size=math.hypot(u,v)
    def shifted(t):return pin.translate((0,t*u/size,t*v/size))
    d=[moving.distance(shifted(x))for x in (0,.25)]
    assert abs(d[0]-(2.42-size))<1.e-5 and abs(d[1]-(d[0]-.25))<1.e-5
    block=clash(moving,shifted(.4))
    assert block>0
    print('Roll %+d deg. Gap %.5f, after 0.25 mm offset %.5f mm, after 0.40 mm common %.4f mm3.'%(2*sign,*d,block))
# Positive-volume tool obstruction is not removed by accessible bolt heads elsewhere.
tool=cq.Solid.makeCylinder(6,70,(-139,0,171),(1,0,0))
solid=clash(tool,body['C-1'])
assert abs(solid-1858.71098026)<.01
print('Axial driver through C-1 %.4f mm3. Stage off the chassis.'%solid)
# OD44 continuous ring gauge cannot pass 42 mm bore by axial translation undeformed.
for side in (-1,1):
    stop=body['ring'+str(side)]
    through=clash(body['equalizer'],stop.translate((side,0,0)))
    assert through>1
    print('Rigid ring %d at 1 mm out %.3f mm3. Actual split ring, tool and elastic stroke need separate evidence.'%(side,through))

