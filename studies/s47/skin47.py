# SPDX-License-Identifier: MIT
"""Changes to G47 skin in local CAD coordinates. The sloping returns are integral to each outboard panel."""
from base47 import *
def skin(D):
 new={}
 for p,s in [('D',1),('U',-1)]:
  for name,x,X in [('aft',-154,30.8),('fore',32.2,211)]:
   k=p+name+'_cover'
   t=flipped(s,D[k])
   a=cq.Workplane('YZ',origin=(x,0,0)).polyline([(355,199),(355,196),(284,180.5),(280,180.5),(280,183.0),(283.5,183.0),(352.4,198.04),(352.4,199)]).close().extrude(X-x).val()
   for i in range(5):
    u=x+(X-x)/2+27*(i-2)
    hole=cq.Workplane('XY',origin=(u,309,175)).slot2D(38,5,90).extrude(30).val()
    a=a.cut(hole)
   t=t.fuse(a).clean()
   assert t.isValid() and len(t.Solids())==1
   new[k]=flipped(s,t)
 old=D['S46_return']
 extension=cq.Workplane('XZ',origin=(0,-303,0)).polyline([(-11,500),(-10,515),(42,520),(76,515),(91,502),(91,446),(45,456),(23,479)]).close().extrude(2.6).edges('|Y').fillet(7).val()
 ledge=cq.Workplane('YZ',origin=(85.6,0,0)).polyline([(-304,455),(-289,465),(-285,479),(-285,506),(-304,505)]).close().extrude(2.6).edges('|X').fillet(3).val()
 tip=cq.Workplane('YZ',origin=(140.4,0,0)).polyline([(-268,392),(-230,381),(-204,387),(-204,402),(-266,400)]).close().extrude(2.6).edges('|X').fillet(3).val()
 h=old.fuse(extension,ledge,tip).clean()
 assert h.isValid() and len(h.Solids())==1
 new['S46_return']=h
 return new
def make():
 D=load(out.joinpath('station.zip').read_bytes())
 J=skin(D)
 save(Path('parts/lips.zip'),J)
 save(Path('parts/wire-after.zip'),{k:J.get(k,D[k])for k in ['S25_line','S46_rear','S46_return','S46_apron']})
 wr('lips-delta','id sign kg x y z release',[[k,s,s*t.Volume()*1.27e-6,*t.Center().toTuple(),0]for k,q in J.items()for s,t in [(1,q),(-1,D[k])]])
 D.update(J)
 assert not verify(D,J,'lips-fit')
if __name__=='__main__':make()

