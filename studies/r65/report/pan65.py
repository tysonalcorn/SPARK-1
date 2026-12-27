# SPDX-License-Identifier: MIT
"""Optional STEP/BREP replay. Requires original S60 and EE64 archives and CadQuery 2.7.0."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from hashlib import sha256
import sys,tempfile,cadquery as cq
def member(path,suffix,sha):
 assert sha256(path.read_bytes()).hexdigest()==sha
 with ZipFile(path)as z:
  name,=[n for n in z.namelist()if n.endswith(suffix)]
  return z.read(name)
def bounds(q):
 a=q.BoundingBox()
 return (a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax)
def hits(a,b):
 p,q=bounds(a),bounds(b)
 if any(p[i]+.0001>=q[i+3]or q[i]+.0001>=p[i+3]for i in range(3)):return 0
 return sum(x.Volume()for x in a.intersect(b).Solids())
def box(x,u,z):
 return cq.Solid.makeBox(u-x,112,z,(x,-56,0))
s,e=map(Path,sys.argv[1:])
with tempfile.TemporaryDirectory()as temp:
 q=Path(temp)/'fixture.step'
 q.write_bytes(member(e,'transfer_fixture.step','3d801400ed9155d78b69b313730f3d36e78d96991d55cbeefa9379aedcd09f21'))
 fixture=cq.importers.importStep(str(q)).solids().vals()
beds=sorted([a for a in fixture if bounds(a)[5]>50],key=lambda a:bounds(a)[0])
tools=sorted((round(w.Center().x),round(w.Center().y,1))for w in fixture if bounds(w)[5]<50)
for variant in ('U','B'):
 fname='S60-'+variant+'-lower.zip'
 content=member(s,fname,'125d6c818b9f62658ffede4e0b3f0b2c5b11de93d6a6bdd39decd4c4680a12f0')
 print('S60',variant,'native lower',sha256(content).hexdigest())
 with ZipFile(BytesIO(content)) as z:
  shape=cq.Shape.importBrep(BytesIO(z.read('assembly.brep')))
  parts=dict(zip(z.read('order.txt').decode().splitlines(),shape.Solids(),strict=True))
 assert len(parts)==(166 if variant=='U'else 298)
 positions=sorted((round(w.Center().x),round(w.Center().y,1))for k,w in parts.items()if k.startswith('Pclip'))
 print('plate clip axes',positions,'EE64 tool centers',tools)
 for z in [57,62]:
  for n,base in enumerate([*beds,box(-15,-7,57)]):
   v=base.translate((0,0,z-57))
   clashes=[(k,round(h,3))for k,a in parts.items()if (h:=hits(v,a))>1e-4 and (z==57 or k not in ['D58_base','D58_pack','strap0','strap1'])]
   print('bed',n,'Z',z,'solid intersections',clashes)
 # Split beds in alternating bands. Test full contact area, lift path, then the independent legacy transfer envelope.
 rail0,rail1=[bounds(parts['railP'+str(i)])for i in range(2)]
 x0,x1=(rail0[0]-4,rail1[3]+4)
 mask=set(['D58_base','D58_pack','strap0','strap1'])
 deck=parts['D58_base']
 print('rear end and forward start mm',round(x0,4),round(x1,4))
 for y0,y1 in [(25,37),(42,54)]:
  strips=[cq.Solid.makeBox(b-a,y1-y0,62,(a,y,0)) for y in (-y1,y0)for a,b in ((-765,x0),(x1,126))]
  clashes=[(k,round(h,3))for pad in strips for k,a in parts.items()if k not in mask and(h:=hits(pad,a))>1e-4]
  witness=[cq.Solid.makeBox(309,y1-y0,.1,(-168,y,57)) for y in (-y1,y0)]
  print('pair transverse',y0,y1,'bed conflicts',clashes,'100 micron underside strip void mm3',[round(w.Volume()-hits(w,deck),3)for w in witness])
 for e in (0,1):
  b=[-668,-83,62,141,83,155]if not e else[-671.42502,-87.68376,57.31069,144.42502,87.68376,159.68931]
  gauge=cq.Solid.makeBox(*(b[i+3]-b[i]for i in range(3)),b[:3])
  clashes=[(k,round(h,3))for k,a in parts.items()if k not in mask and not k.startswith('Pclip')and (h:=hits(gauge,a))>1e-4]
  print('horizontal withdrawal after support and clip removal, one-axis envelope',e,'hits',clashes)
print('Bed 3 is a separate 8 mm wide X coupon only, not a load-bearing solution. No support or tool-path approval.')
