# SPDX-License-Identifier: MIT
from base import *
# All dimensions mm. One closed, inert service cassette. Projected blank geometry only.
def idx(k):return int(k.split('-')[0])if k[0].isdigit()else -1
def removed(k):
    n=idx(k)
    if n in [1454,1455,1456,1457,1459,1460,1461,1462]:return False
    return G.get(k)=='03-battery' or n in [987,1623,1626,1650,1653] or 1016<=n<=1023
R={k:v for k,v in original.items()if not removed(k)}
N={};meta={};stages={}
def put(id,v,mat='al',lot='guide',g=None):
    v=v.clean()
    assert id not in R and len(v.Solids())==1 and v.isValid()and id not in N,id
    mass=g if g!=None else v.Volume()*dict(al=.00270,steel=.00785,liner=.00010,petg=.00127,ins=.0014)[mat]
    N[id]=v;meta[id]=dict(id=id,lot=lot,material=mat,g=round(mass,5),bounds=fmt(bb(v)),volume=round(v.Volume(),4),release=0)
def sides(y,Y,s):return sorted([y*s,Y*s])
def band(x,y,z,X,Y,Z,s):
    lo,hi=sides(y,Y,s)
    return b(x,lo,z,X,hi,Z)
def drill(x,y,z,d,l):return c(x,y,z,d,l,(1,0,0))
def hexcap(x,y,z,d,L):
    # M5 / M4 ISO 4762 major and socket gauges, no thread model
    dia,af={5:(8.5,4),4:(7,3)}[d]
    h=c(0,0,0,d,L).fuse(c(0,0,L,dia,d)).cut(cq.Workplane('XY').polygon(6,af/math.cos(math.pi/6)).extrude(d).val().translate((0,0,L+d*.4)))
    return h.rotate((0,0,0),(0,1,0),90).translate((x-L,y,z))
for s in [-1,1]:
    suffix='L' if s>0 else 'R'
    # same four fastener axes and actual inherited sockets. Rear stop joined to each bearer.
    rail=band(-114,44,228,210,76,241,s).fuse(band(-114,44,241,-107,76,270,s))
    for x in (-62,62):
        rail=rail.cut(c(x,60*s,225,5.6,18)).cut(c(x,60*s,233.2,10.5,12))
    put('runner_'+suffix,rail)
    for z in (259,374):
        r=72 if s==1 else 82
        # one end bolts to the post. The front bored end retains the stop.
        v=band(r,96,z-7,r+4.25,132,z+7,s).fuse(band(r,96,z-7,208,106,z+7,s))
        v=v.cut(drill(r-1,125*s,z,5.6,10)).cut(drill(190,102*s,z,5,20))
        put(f'stay_{suffix}_{z}',v)
# Lower tray, edge stand-offs, welded sleeve layout. The internal pack must be loaded from the front.
P='cassette'
put('cassette_floor',b(-107,-81,241,205,81,242.5),'al',P)
put('back',b(-107,-94.5,242.5,-105.5,94.5,404),'al',P)
put('top',b(-105.5,-94.5,402.5,205,94.5,404),'al',P)
put('rear_pad',b(-105.5,-80,250,-100.5,80,396),'liner',P)
for s in (-1,1):
    v=band(-105.5,93,247.5,205,94.5,402.5,s).fuse(band(-105.5,79,246,205,94.5,247.5,s)).fuse(band(-105.5,79,242.5,205,81,246,s))
    put('cheek_'+str(s),v,'al',P)
    put('side_liner_'+str(s),band(-100,88,251,200,93,394,s),'liner',P)
    for x in (-78,55,158):
        put(f'foot_{s}_{x}',band(x,8,242.5,x+36,78,247.5,s),'liner',P)
        put(f'pad_{s}_{x}',band(x,8,398,x+36,78,402.5,s),'liner',P)
put('B60_volume',b(-100,-87.5,247.5,200,87.5,397.5),'pvc pack',P,12500)
for z in (259,374):
    v=b(208,-106,z-10,219,106,z+10)
    for s in (-1,1):
        v=v.cut(drill(207,s*102,z,5.6,15)).cut(drill(209,s*65,z,4,11))
        put(f'keeper_M5x20_{s}_{z}',hexcap(219,s*102,z,5,20),'steel','keeper')
        put(f'bumper_{s}_{z}',band(200,14,z-9,208,78,z+9,s),'liner','keeper')
    put(f'keeper_{z}',v,'al','keeper')
# Two bars block carrier ears and case independently of skin. Filler shoes transfer end load.
for s in [-1,1]:
    for z in (259,374):put(f'heel_{s}_{z}',band(205,91,z-9,208,94.5,z+9,s),'al',P)
# Port at +X is a design requirement, not a known production exit.
put('isolated_breakout',b(201,-41,286,230,41,347),'TBD','protected volume',92)
put('SB120_space',b(230,-52.3,301,258,52.3,352),'TBD','protected volume',147)
put('charge_space',b(230,-42,279,258,42,298),'TBD','protected volume',58)
# Rounded service cover split on centerline. Front fasteners touch stationary spacers only.
def fil(v,r,x):
    return v.fillet(r,[e for e in v.Edges() if e.Center().x>x-.01])
# SPARK-1 R47 original relief with 0.8 mm face detail.
def decorate(h,s,height=.8):
    """h is an individual pre-drilled half mounted in world coordinates. Returns one solid."""
    positive=s>0
    # Slanted orange field at bottom, dark raised sill and three dark horizontal or two vertical ribs.
    g=1.5
    flash=[(g,251),(36,251),(48,284),(g,284)] if positive else [(-48,251),(-g,251),(-g,284),(-36,284)]
    def pad(contour,r=1.8):
        return cq.Workplane('YZ',origin=(268.9,0,0)).polyline(contour).close().extrude(height+.1).edges('|X').fillet(r).val()
    def rect(a,b,c,d,r):
        return pad([(a,b),(c,b),(c,d),(a,d)],r)
    regions=[pad(flash),rect(g if positive else -26,233,26 if positive else -g,247,3)]
    if positive:regions.extend(rect(4,z,53,z+9,3)for z in (311,327,343))
    else:regions.extend(rect(y,311,y+10,352,3) for y in (-30,-13))
    return h.fuse(*regions).clean(),regions

cover=fil(b(145,-110,203,269,110,403),22,269).cut(fil(b(144,-107.6,205.4,266.6,107.6,400.6),19.6,266.6)).cut(b(140,-103,399,211,103,420))
for s in (-1,1):
    h=cover.intersect(band(144,.5,202,270,111,404,s))
    for z in (259,374):
        h=h.cut(drill(265,65*s,z,4.8,10))
        put(f'tube_{s}_{z}',drill(219,65*s,z,10,47.6).cut(drill(218,65*s,z,4.6,50)),'al','cover')
        put(f'cowl_M4x55_{s}_{z}',hexcap(269,65*s,z,4,55),'steel','cover')
    h,_=decorate(h,s)
    put('cowl_'+str(s),h,'petg','cover')
# S44 fascia replaces three front button screws at original tray pitch.
def trim(k,q):put('trim_'+k,q,'petg','finish')
def roundrect(q,ax,rad):return q.fillet(rad,[e for e in q.Edges() if abs(e.tangentAt().toTuple()[ax])>.999])
def localarm(v):return v.rotate((0,0,0),(0,1,0),-10).translate((-145.72475,0,644.51305))
for n in [1847,1850,1853]:
    k=next(k for k in R if idx(k)==n)
    v=R.pop(k);put('bezel_M3_'+str(n),v.translate((2,0,0)),'steel','finish')
q=roundrect(b(340,-324,423,347.5,-118,455.5),0,8)
q=q.cut(b(339,-186,420,344,-116,441))
for y in (-308,-216,-140):
    q=q.cut(drill(339,y,445,3.6,10)).cut(drill(342,y,445,6.6,9))
q=q.cut(roundrect(b(345.5,-276,429,349,-186,441),0,4))
trim('tray',q)
# Split cover crosses the 12 x 34 mm yoke web only. Two independent male/female fastener gauges.
q=roundrect(b(92,-241,-27,246,-233.6,27),1,15)
q=q.cut(roundrect(b(118,-242,-9,218,-238.5,9),1,8))
for i in (115,223):
    q=q.fuse(b(i-7,-237,-26,i+7,-219,26).cut(b(i-8,-233.6,-17.6,i+8,-217,17.6)))
    for sg in (-1,1):
        z=sg*21.4;q=q.cut(c(i,-243,z,3.6,28,(0,1,0))).cut(c(i,-241,z,6.4,3.8,(0,1,0)))
        v=c(i,-237.2,z,3,20,(0,1,0)).fuse(c(i,-240.2,z,5.5,3,(0,1,0)))
        put(f'bezel_arm_M3_{i}_{sg}',localarm(v),'steel','finish')
    q2=b(i-7,-219,-26,i+7,-216,26)
    for z in (-21.4,21.4):q2=q2.cut(c(i,-220,z,3,12,(0,1,0)))
    put(f'bezel_bar_{i}',localarm(q2),'al','finish')
trim('forearm',localarm(q))

