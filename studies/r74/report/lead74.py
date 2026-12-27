# SPDX-License-Identifier: MIT
"""EE74 connector vs. separate S69 relay and monitor reservations.
Only the case volumes in this comparison. No full chassis or harness.
"""
import sys,csv,math
from pathlib import Path
import cadquery as cq
S,E=map(Path,sys.argv[1:])

def table(p):
    with p.open(newline="") as f:return list(csv.DictReader(f))
def box(x,y,z,X,Y,Z):
    return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def overlap(a,b):
    return sum(s.Volume() for s in a.intersect(b).Solids())
def close(a,b):
    assert abs(a-b)<1e-5,(a,b)
# S69 mm, local axis-aligned reservations. Check volumes against the six
# source box volumes, not against supplier CAD.
relays=[box(-47.5,y,630.5,72.5,y+22.5,728.5)for y in (-23.5,1)]
heights={r['id']:float(r['dz']) for r in table(S/'out/panel_index.csv')}
monitors=[]
for i,y in enumerate([-45.5,-69.5,28,52]):
    dz=heights['E73_panel_MM20_'+str(i)]
    monitors.append(box(-42,y,621.2+dz,72.5,y+17.5,737.8+dz))
for o in relays:close(o.Volume(),264600)
for o in monitors:close(o.Volume(),233637.25)
cases=relays+monitors
plain=box(-55,-11,733,-35,11,780)
end=box(-55,-11,723,-35,11,755)
for name,obj,expect in [('end',end,1375),('inline',plain,0),('unmate -12',plain.translate((0,0,-12)),1875)]:
    vol=sum(overlap(obj,v) for v in cases)
    close(vol,expect)
    print(f"{name}: overlap {vol:.2f} mm3")
gauge=cq.importers.importStep(str(E/'rightangle.step')).val().Solids()
assert len(gauge)==4
for obj,rec in zip(gauge,table(E/'tables/rightangle.csv'),strict=True):
    assert obj.isValid()
    close(obj.Volume(),float(rec['volume']))
    b=obj.BoundingBox()
    for v,w in zip((b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax),map(float,rec['bound'].split()),strict=True):close(v,w)
    d=min(obj.distance(v)for v in cases)
    assert d>0
    print(f"{rec['id']} R39 to nearest of six cases {d:.4f} mm")
close(gauge[0].Volume(),math.pi*4.35**2*(math.pi*39/2+13))
# Same exit section per EE74. Vary only radius, z(housing)=783-R, half-height 11.
# The positive-Y panel monitor starts at Y=52. Compare its 17.5-mm width.
for R in (35,39,43.5,50):
    obj=gauge[1].translate((0,0,39-R))
    d=min(obj.distance(v)for v in cases)
    volume=sum(overlap(obj,v)for v in cases)
    close(volume,7*17.5*max(0,R-42.2))
    print(f"R{R}: housing to S69 cases {d:.3f} mm, overlap {volume:.3f} mm3")
v=overlap(gauge[1],monitors[-1].translate((0,0,8)))
close(v,588)
print(f"Moving MM20_3 back to the original row adds {v:.3f} mm3 overlap at R39.")
print("Only case envelopes. Recheck the rail, terminal exits, true connector, strain relief and external latch access.")
