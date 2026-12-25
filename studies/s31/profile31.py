"""Project-authored dimensional approximation. Slot flanks and internal webs unverified."""
import cadquery as cq
from functools import lru_cache
# Keep comparison datums explicit. Slot back flanks and internal webs approximate.
MOUTH, LIP, ROOT = 5.26, 1.50, 6.34
Z = (0,0,1)
def box(x,y,z,dx,dy,dz):
    return cq.Solid.makeBox(dx,dy,dz,(x,y,z))

def cyl(r,h,p=(0,0,0),v=Z):
    return cq.Solid.makeCylinder(r,h,p,v)

def prism(points,z,length):
    return cq.Workplane('XY',origin=(0,0,z)).polyline(points).close().extrude(length).val()

def one(s):
    a=s.Solids()
    assert len(a)==1 and a[0].Volume()>0
    return a[0]

def slot(x,y,angle,z,length):
    # Origin at slot center on outer face. Negative Y goes into profile.
    p=[(MOUTH/2,1),(MOUTH/2,-LIP),(5,-LIP),(5,-4.7),(3.36,-ROOT)]
    return prism(p+[(-u,v) for u,v in reversed(p)],z,length).rotate((0,0,0),Z,angle).translate((x,y,0))

@lru_cache(None)
def profile(w,length,post):
    a=cq.Workplane("XY").rect(w,20).extrude(length).edges("|Z").fillet(1.5).val()
    tools=[slot(w/2,0,-90,-1,length+2),slot(-w/2,0,90,-1,length+2)]
    for x in ((-10,10) if w==40 else (0,)):
        tools += [slot(x,10,0,-1,length+2),slot(x,-10,180,-1,length+2),
                  cyl(2.095,length+2,(x,0,-1))]
        if post:
            tools += [cyl(2.5,19,(x,0,-1)),cyl(2.5,19,(x,0,length-18))]
    if w==40:
        # Closed cellular middle of the rectangular section, not another open slot.
        p=[(-6.34,-3.3),(-4.2,-5.44),(4.2,-5.44),(6.34,-3.3)]
        tools.append(prism(p+[(x,-y) for x,y in reversed(p)],-1,length+2))
    return one(a.cut(*tools))
