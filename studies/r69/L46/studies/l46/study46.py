# SPDX-License-Identifier: MIT
# Original L46 digital comparison. No operational or fabrication approval.
from core import *
from math import *
def rot(q,a):return q.rotate((0,0,0),(0,0,1),a)
def mirror(q,x,y):
 if x<0:q=q.mirror('YZ')
 if y<0:q=q.mirror('XZ')
 return q
def lock(n):return n.startswith('N46_park_')
def nut(x,y,z,h=6,af=10):
 return hexagon(x,y,z,h,af).cut(cz(x,y,z-1,z+h+1,3))
def design46(S):
 D={};A=[];U=[];F=[]
 def put(n,p,stock='6061',group='ring'):
    n='N46_'+n
    p=p.clean();assert len(p.Solids())==1 and p.isValid(),n
    D[n]=p
    x,y,z=p.Center().toTuple()
    A.append(dict(id=n,mode=group,stock=stock,kg=vol(p)*(.00000270 if stock=='6061'else .00000785),x=x,y=y,z=z,bounds=brief(p),release=0))
 def steel(n,p):put(n,p,'steel')
 def washer(n,x,y,z):steel(n,ring(3.25,5.4,z,z+1.8).translate((x,y,0)))
 def space(n,x,y,z,h,R):put(n,ring(3.45,R,z,z+h).translate((x,y,0)))
 lo=ring(78,125,936.5,946)
 hi=ring(92.5,118.5,963.8,973.3)
 shelf=S['R39']
 j=0
 for sy in (-1,1):
    y=116.5*sy;W=52 if sy>0 else 42
    beam=mirror(box(-W+.3,W-.3,109,135,845,865),1,sy)
    for sx in (-1,1):
        x=sx*(W-10.5);v=125*sy
        beam=beam.cut(cz(x,v,844,862,2.5),box(x-8,x+8,v-4,v+4,844,846.6))
        steel('end_'+str(j),cap(x,-v,-843,2.5,5,16,4,4.25).rotate((0,0,0),(1,0,0),180))
        beam=beam.cut(cz(12*sx,y,844,866,3.4))
        for k,x1,y1 in [('X',62*sx,79*sy),('Y',12*sx,y)]:
            ID=k+str(j)
            F.append(dict(id=ID,x=x1,y=y1,bar=k+str(sx if k=='X'else sy),release=0))
            lo=lo.cut(cz(x1,y1,935,947,3.4),cz(x1,y1,942.5,947,5.8))
            steel('stud'+ID,cap(x1,y1,944.3,3,6,110,5,5))
            space('stilt'+ID,x1,y1,865,71.5,8)
            if k=='X':steel('bush'+ID,ring(3.4,4.99,855.25,864.75).translate((x1,y1,0)))
            washer('top'+ID,x1,y1,942.5)
            washer('under'+ID,x1,y1,843.2)
            steel('nut'+ID,nut(x1,y1,837.2))
        j+=1
    put('transverse_'+str(sy),beam)
 for sx in [-1,1]:
    # Screw enters from the outer side after collar removal. Positive metal blockage while parked.
    dog=cq.Solid.makeCylinder(2,20,(94.5,0,959.2),(1,0,0)).fuse(cx(114.5,118.5,0,959.2,3.5))
    dog=dog.cut(hexagon(0,0,116.5,4,3).rotate((0,0,0),(0,1,0),90).translate((0,0,959.2)))
    sh=box(100.5,118.1,-14.5,14.5,946,963.8).cut(cx(100,119,0,959.2,2),cx(114.5,119,0,959.2,3.8))
    for y in [-8,8]:sh=sh.cut(cz(109,y,945,965,3.4))
    put('guide'+str(sx),mirror(sh,sx,1))
    put('park_'+str(sx),mirror(dog,sx,1),'steel','transport')
    shelf=shelf.cut(mirror(cx(93,99,0,959.2,2.25),sx,1))
 for j,(x,y) in enumerate([(109*s,t)for s in [-1,1]for t in [-8,8]]+[(x,y)for x,y in station(109,10) if abs(y)>1]):
    U.append(dict(id=j,x=x,y=y,release=0))
    if j>=4:space('bumper'+str(j),x,y,946,17.8,8)
    hi=hi.cut(cz(x,y,962,975,3.4),cz(x,y,969.6,974,5.9))
    lo=lo.cut(cz(x,y,935,947,3.4))
    steel('link'+str(j),cap(x,y,971.4,3,6,45,5,5))
    washer('seat'+str(j),x,y,969.6)
    washer('lock'+str(j),x,y,934.7)
    steel('keeper'+str(j),nut(x,y,928.7))
 put('low',lo);put('high',hi);put('ledge',shelf,group='moving')
 return D,A,F,U
def existing():
 return dict(zip(Path('hub44.txt').read_text().splitlines(),cq.Shape.importBrep('hub44.brep').Solids(),strict=True))
def motor46(S):
 H=existing()
 H['hanger']=S['hanger']
 D={};A=[]
 def put(n,q,kind='Al',kg=None):
    q=q.clean();assert q.isValid()and len(q.Solids())==1,n
    m=vol(q)*(2.7 if kind=='Al'else 7.85)/1e6 if kg==None else kg
    D[n]=q
    A.append(dict(id=n,material=kind,kg=m,bounds=brief(q),release=0))
 for k,q in H.items():
    if k.startswith(('front','rot'))or k in ('mount','C60'):D[k]=q
    elif k.startswith(('post','land','spindle','takeoff')):continue
    elif k in ('eth','power'):
        D[k]=q.fuse(cz(4 if k=='eth'else -4,0,785.2,820.22,3)).clean()
        assert len(D[k].Solids())==1
    elif k=='RJ45':D[k]=q
    else:D[k]=q.translate((0,0,-35))
 # Use a plain stepped shaft ending under the old brake. Shoulder fits through assumed clear rotor.
 ax=H['spindle'].fuse(ring(9.5,13,810,826),ring(9.5,14.3,836,838.1),ring(9.5,12.5,797.5,810.1))
 put('spindle46',ax,'steel')
 put('washer46',ring(12.5,21,808.75,810),'MB5 gauge')
 put('nut46',ring(12.5,19,801.75,808.75),'KM5 gauge')
 put('collar46',ring(13.04,21.45,830,836))
 put('sleeve46',ring(13.04,18.97,810,829.93).fuse(ring(13.04,21.45,810,815)))
 # OEM winding bounds. Lump both motor elements under one verified mass.
 put('rotor46',ring(19,22.9,815,830),'rotor included',0.)
 put('stator46',ring(23.5,38,816,829).fuse(ring(24,36.5,829,836),ring(24,36.5,812,816)),'RI70 total',.2704)
 case=ring(38.04,41.5,809,836).fuse(ring(25,40,808,811))
 for j,(x,y)in enumerate(station(52,2,45)):
    case=case.fuse(rot(box(39,52,-7,7,813,821),45+180*j),cz(x,y,813,821,7)).cut(cz(x,y,812,822,2.35))
    put('studD'+str(j),cap(x,-y,-772,2,4,100,3,3.5).rotate((0,0,0),(1,0,0),180),'M4 x100 gauge')
    # Lower standoff face is on top of the shifted bridge, Z788.
    for b,t in [(788,813),(821,857)]:
        put('postD'+str(j)+'_'+str(b),ring(2.4,5,b,t).translate((x,y,0)))
 put('pot46',case)
 return D,A

if __name__=='__main__':
 S={k:cq.Shape.importBrep(k+'46.brep').Solids()[0]for k in ('R39','hanger')}
 C,A,F,U=design46(S);save('parts46',A);save('feet46',F);save('links46',U)
 D,B=motor46(S);save('motor46',B)
 for n,H in [('cage46',C),('direct46',D)]:save_cad(n,H);export(n,H)
