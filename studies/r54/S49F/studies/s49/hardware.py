# SPDX-License-Identifier: MIT
"""Controller-cooling interface. Manufacturer P025.027.E201, p1 and p. operating conditions.
Model at original reservation without any transposition or shortening of the cable bays."""
from basis import *
def xrod(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,(x,y,z),(1,0,0))
def screw(x,y,z,d,l,h,head,af,axis='+'):
 if axis=='X':
  a=xrod(x-l,y,z,d*.5,l).fuse(xrod(x,y,z,head*.5,h))
  return a.cut(cq.Workplane('YZ',origin=(x+.48*h,y,z)).polygon(6,af/math.cos(math.pi/6)).extrude(h).val()).clean()
 if axis=='-':return screw(x,y,-z,d,l,h,head,af).mirror('XY')
 a=post(x,y,z-l,d*.5,l).fuse(post(x,y,z,head*.5,h))
 return a.cut(cq.Workplane('XY',origin=(x,y,z+h*.47)).polygon(6,af/math.cos(math.pi/6)).extrude(h).val()).clean()
