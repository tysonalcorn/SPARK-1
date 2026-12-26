"""L26 original part geometry in mm. Supplier interfaces are dimension checks, not imported models."""
from neck import *
def rows(n):return list(csv.DictReader(open(n+'.csv')))
def remove(k):return k in {x['id']for x in rows('S47-delta')if x['group']=='trial' and x['action']=='remove'}
def pos(q,x,y):return q.translate((x,y,0))
def polar(x,y):return math.degrees(math.atan2(y,x))
def band(a,b,z,Z):return ring(a,b,z,Z)
def sockets(v):
 S={}
 for i in range(4):
    for j,y in enumerate((-6,6)):
        k='L%d_bushing%d'%(i,j)
        S[k]=v[k].cut(rz(cx(145.36,146.7,y,923.8,2.63),at(i)))
 return S
def build(v):
 D={};m=[]
 def add(k,q,b='AL',known=None,rotation='fixed'):
    assert q.isValid()and len(q.Solids())==1,(k,len(q.Solids()),q.isValid())
    D[k]=q.Solids()[0];c=q.Center()
    m.append(dict(id=k,basis=b,rotation=rotation,g=known or vol(q)*dict(AL=.0027,steel=.00785,poly=.0013)[b],x=c.x,y=c.y,z=c.z,bounds=brief(q),release=0))
 for k,q in sockets(v).items():add(k,q,'steel')
 yoke=bore(v['Y_plate'],0,0,864,874,46)
 # cylinder machined to H7-region dimensional goal per manual. Only axial boundaries, no supplier pattern.
 seat=band(41,58,873,879).fuse(band(41,44,879,940),band(40.010,44,940,950),band(31.5,44,950,954.4)).clean()
 for i,(x,y) in enumerate(station(52,6,30)):
    yoke=bore(yoke,x,y,864,874,2.5)
    seat=bore(seat,x,y,872,880,2.80)
    add('seat_M5_'+str(i),cap(x,y,879,2.5,5,14,4,4.25),'steel')
 add('housing_seat',seat)
 output=band(17,35,955,980.7).cut(cz(0,0,954,962,30.006),cz(0,0,954,962.4,24.7))
 # flange clearance at inner R24.7, annular seating face R24.7..29.995
 output=drill(output,30,969,982,2,6,30)
 add('load_pilot',output,'AL',rotation='head')
 body=band(9,40,877.8,950).fuse(band(9,29.8,950,957),band(9,29.995,957,962)).clean()
 add('80H_hollow_interface',body,'OEM gauge',1250,'integrated')
 # Rotating limb. One piece analytical crown with a keeper below the ring gear.
 crown=v['crown'].fuse(band(63,67,935,981.0),band(63,76,935,944),band(63,79,976.7,981)).clean()
 add('keeper_crown',crown,'AL',rotation='head')
 # Fixed capture on separate stations centered on the diagonal ribs of the Y plate.
 for i,(u,w)in enumerate(product([-1,1],repeat=2)):
    t=polar(u*62,w*116)
    base=box(78,100,-11.8,11.8,873,944.35).fuse(box(68.5,100,-11.8,11.8,924.65,934.65)).clean()
    base=base.cut(box(90,96,-12,12,879,921))
    top=box(68.5,100,-11.8,11.8,944.35,954.35)
    for j,s in enumerate((-5.85,5.85)):
        a=math.radians(t);x=84.5*math.cos(a)-s*math.sin(a);y=s*math.cos(a)+84.5*math.sin(a)
        assert abs(math.hypot(x,y)-math.hypot(84.5,s))<.000001
        yoke=bore(yoke,x,y,864,874,3.35)
        base=bore(base,84.5,s,872,945,3.35);top=bore(top,84.5,s,944,955,3)
        add('jaw_M6_%d_%d'%(i,j),cap(x,-y,-863.4,3,6,90,5,5).rotate((0,0,0),(1,0,0),180),'steel')
        add('jaw_W_%d_%d'%(i,j),pos(band(3.2,5.5,863.4,865),x,y),'steel')
    add('lower_jaw_'+str(i),rz(base,t));add('upper_jaw_'+str(i),rz(top,t),'steel')
 # Separate emergency brake trial, centered at X90. Additional fasteners listed explicitly as open.
 bx=90.125
 # Twin ears from the new yoke. Shim fit remains a manufacturing gate.
 for j,y in enumerate((-46,46)):
    tab=box(47,99,y-7,y+7,865,873)
    yoke=yoke.fuse(tab)
    yoke=bore(yoke,bx,y,864,874,3)
    add('brake_post%d'%j,pos(band(3.4,6.5,873,917),bx,y))
    add('brake_B6_%d'%j,cap(bx,y,927,3,6,60,5,5),'steel')
 shelf=cz(bx,0,917,927,38).fuse(box(bx-8,bx+8,-53,53,917,927))
 shelf=bore(shelf,bx,0,916,928,6.2)
 for y in (-46,46):shelf=bore(shelf,bx,y,916,928,3.35)
 for j,(x,y)in enumerate(station(33,3,0)):
    shelf=bore(shelf,bx+x,y,916,925,2)
 add('brake_face',shelf.clean())
 add('BFK551_05_33008169',pos(band(4,37.5,882.2,917),bx,0),'OEM gauge',680)
 sleeve=band(6,13,927,961)
 for z in (927,954):
    sleeve=bore(sleeve,0,0,z-.01,z+7.01,11.01)
    add('bearing608_'+str(z),pos(band(4,11,z,z+7),bx,0),'SKF gauge',12)
 add('bearing_block',pos(sleeve,bx,0))
 add('brake_shaft',cz(bx,0,883,979.2,4),'steel',rotation='pinion')
 add('MSGA1_18_blank',pos(band(4,7.5,961.7,966.7).fuse(band(4,10,966.7,976.7)).clean(),bx,0),'KHK gauge',20,'pinion')
 add('wheel_162_blank',band(72,82,966.7,976.7),'steel',rotation='head')
 add('drilled_plate',yoke)
 return D,m
if __name__=='__main__':
 V=unpack('S47')
 p,m=build(V);export('base',p);save_cad('base',p);save('base-mass',m)
 print(len(p),sum(k['g'] for k in m))
