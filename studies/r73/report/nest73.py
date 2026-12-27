# SPDX-License-Identifier: MIT
"""S68. Can an empty hard-stop ring both accept and locate an off-centre sample?
Pass the S68 study root. Conditional bounds only, no material model."""
import math,csv,itertools,sys
from pathlib import Path
import cadquery as cq

base=Path(sys.argv[1])
def bodies(stem,n):
    a=cq.importers.importStep(str(base/'exchange'/(stem+'.step'))).solids().vals()
    assert len(a)==n and all(x.isValid() for x in a)
    return a
def common(a,b):return sum(q.Volume()for q in a.intersect(b).Solids())
def near(x,y):assert abs(float(x)-float(y))<1.e-5, (x,y)
ring,block=sorted(bodies('coupon',2),key=lambda x:x.Volume())
a=block.BoundingBox()
b=ring.BoundingBox()
for actual,target in zip((a.xlen,a.ylen,a.zlen,a.zmin,b.zlen),(24,30,38,0,4)):
    near(actual,target)
parts=[q.translate((-181.5,0,0)).rotate((0,0,0),(0,1,0),90).translate((0,0,26)) for q in bodies('edge24',11)]
sample,=[p for p in parts if abs(p.Volume()-block.Volume())<.01]
near(common(sample,block),block.Volume())
parts.remove(sample)
near(min(p.distance(ring)for p in parts),5.5)
pads=[p for p in parts if abs(p.Volume()-440)<.00001]
assert len(pads)==2
for x in pads:
    near(x.distance(block),0)
    near(x.BoundingBox().ylen,16)
near(pads[0].distance(pads[1]),24)
near(block.distance(ring),.6)
print('Both samples coincide. Nominal jaw gap 24 mm. Minimum tip to ring 5.500 mm.')
counts={};most=0
for row in csv.DictReader((base/'out/coupon_registration.csv').open()):
    g,x,y,yaw,loss=map(float,(row[k] for k in ['radial_gap','dx','dy','yaw_deg','per_side_loss']))
    corners=[complex(i*a.xlen/2,j*a.ylen/2)*complex(math.cos(math.radians(yaw)),math.sin(math.radians(yaw)))+complex(x,y)
             for i,j in itertools.product((-1,1),repeat=2)]
    need=max(max(abs(p.real)-a.xlen/2,abs(p.imag)-a.ylen/2) for p in corners)+loss
    most=max(most,need)
    near(g-need,row['minimum'])
    ok=g-need>1e-6
    assert ok==bool(int(row['clear']))
    counts.setdefault(g,[]).append(ok)
assert len(counts)==3 and all(len(a)==90 for a in counts.values())
for g,t in counts.items():print('Gap %.1f mm. Clear %d/90.'%(g,sum(t)))
# Even granting an ideal 0.5 mm squeeze on each side, permitted 0.05..1.0 mm compression
# implies |dx| <= 0.45 at zero yaw. For any constant squeeze the bound is <= 0.475.
best=(1-.05)/2
assert most>.8 and best<.5
test=block.translate((.55,0,0))
near(test.distance(ring),.05)
near(common(test,ring),0)
print('Containment gap > %.6f mm required for every incoming case, but <= %.3f mm for all free positions at zero yaw with optimal symmetric squeeze.'%(most,best))
print('The nominal ring admits a +0.55 mm block offset with 0.05 mm remaining. A 23 mm closure would demand -0.05 and 1.05 mm compression.')
# Best possible uncorrected centering for a 16 mm wide pad given yaw about vertical.
for yaw in [1,2]:
    t=math.radians(yaw)
    offset=12*(1/math.cos(t)-1)
    half=8*math.tan(t)
    print('Yaw %d deg. At 23 mm closure and no Y offset, allowable X error %.4f mm.'%(yaw,min(.45+offset,.50-offset)-half))
print('A moving sample may reseat, but no such correcting motion is proven. Check registration independently.')
