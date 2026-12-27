# SPDX-License-Identifier: MIT
"""Independent optional CAD audit of S57. Requires original research data."""
from pathlib import Path
import cadquery as cq
import csv,io,zipfile,sys,collections,hashlib
cq.Shape._bool_op.__defaults__=(False,)
root=Path(sys.argv[1])
def read(n):
 zpath=root/'out'/(n+'.zip')
 print(n,hashlib.sha256(zpath.read_bytes()).hexdigest())
 with zipfile.ZipFile(zpath) as z:
  return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def box(x,y,z,l,b,h):return cq.Solid.makeBox(l,b,h,cq.Vector(x,y,z))
def overlap(x,y):return min(x.xmax-y.xmin,y.xmax-x.xmin,x.ymax-y.ymin,y.ymax-x.ymin,x.zmax-y.zmin,y.zmax-x.zmin)>1e-5
def masshit(s,t):return sum(abs(o.Volume()) for o in s.intersect(t).Solids())
parts=read('S57')
tools=read('tools')
interface=read('interface')
local=cq.importers.importStep(str(root/'exchange'/'receiver.step')).val().Solids()
assert len(local)==len(interface) and all(k.isValid()for k in local)
for k,t in zip(interface,local):
 assert abs(t.Volume()-parts[k].Volume())<.001
print(len(parts),'body records',len(local),'receiver STEP solids matched')
base=parts.pop('X100M_box')
bounds={k:t.BoundingBox()for k,t in parts.items()}
def hits(s):
 b=s.BoundingBox()
 return {k:v for k,t in parts.items() if overlap(b,bounds[k])and(v:=masshit(s,t))>.0001}
for e in [0,1,1.05,1.5,1.9]:
 shape=box(-239-e,-235-e,0,470+2*e,470+2*e,233)
 b=hits(shape)
 print('lateral growth',e,'pairs',len(b),round(sum(b.values()),4),'mm3')
for y in [-1.01,0,1.01]:
 b=hits(base.translate((y,0,0)));print('OEM X offset',y,'mm:',','.join(sorted(b))or 'clear')
for k in [-539,231]:
 b=hits(box(k,-100,10,300,200,140));print('dock approach',k,len(b),'hits',round(sum(b.values()),4))
print('late paths blocked',sum(bool(hits(t))or masshit(t,base)>.0001 for t in tools.values()),'of',len(tools))
# Fixed posts. Seat pattern on a rigid receiver at a small relative angle around Z.
# Only the 8 pin-to-post bores. No block seating or flex credit.
pairs=[(k,'C30_post_'+k.split('_')[1])for k in interface if k.startswith('pin_')]
assert len(pairs)==8
for a in [0,.03,.04,-.04]:
 v=[masshit(parts[i].rotate((0,0,0),(0,0,1),a),parts[j])for i,j in pairs]
 print(f'pattern skew {a:+.3f} deg',sum(x>.0001 for x in v),'of 8 pin/post conflicts, total',round(sum(v),5),'mm3')
# Only the identified 8 countersunk screw heads. Check if a finite face gap exists.
print('minimum bolt to OEM mm',round(min(t.distance(base)for k,t in interface.items()if k.startswith('sole_')),4))

