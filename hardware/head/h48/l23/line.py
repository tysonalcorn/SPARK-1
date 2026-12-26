"""Optional parked retrieval lead. No change to the jaw, tail, key, unplugged end or drive."""
from neck import *
from math import pi,acos,sin,cos
D=unpack('joint')
old=D.pop('1705-S25_line')
Y=-198
rad=45.
phi=acos(1-65/90);x=79-90*sin(phi)
# Match annulus length projected by the original wire stations.
original=2*rad*phi+(x+165)+pi*rad+29+240+pi*rad+(75-bb(D['1706-S25_open_end'])[3])
def diff(a):return rad*(pi+2*a)+119-90*cos(a)+75-x+90*sin(a)-(x+165+pi*rad+29+240)
a,b=0,pi/2
for _ in range(60):
 t=.5*(a+b)
 if diff(t)>0:b=t
 else:a=t
e=[]
def line(p,q):e.append(cq.Edge.makeLine(p,q))
def arc(f,beg,end):e.append(cq.Edge.makeThreePointArc(f(beg),f(.5*(beg+end)),f(end)))
arc(lambda u:(79-rad*sin(u),-218-rad*cos(u),495),0,phi)
arc(lambda u:(x+rad*sin(u),-243+rad*cos(u),495),phi,0)
arc(lambda u:(x-rad*sin(u),Y,540-rad*cos(u)),0,t)
X=x-90*sin(t);Z=540-90*cos(t)
arc(lambda u:(X+rad*sin(u),Y,Z+rad*cos(u)),t,-pi/2)
line((X-45,Y,Z),(X-45,Y,421))
arc(lambda u:(X-rad*cos(u),Y,421-rad*sin(u)),0,pi/2)
line((X,Y,376),(75,Y,376))
arc(lambda u:(75+rad*sin(u),Y-45+rad*cos(u),376),0,pi)
line((75,-288,376),(bb(D['1706-S25_open_end'])[3],-288,376))
path=cq.Wire.assembleEdges(e)
def lumen(R):return cq.Workplane('YZ',origin=(79,-263,495)).circle(R).sweep(path).val()
p=lumen(2.4)
print('A x Z bend mm',math.degrees(t),x,X,Z,path.Length(),original,'new vs old bounds',brief(p),brief(old),vol(p),vol(old))
assert abs(path.Length()-original)<1e-6 and p.isValid()
N={'J23_route':p}
def cy(x,y,Y,z,r):return cq.Solid.makeCylinder(r,Y-y,(x,y,z),(0,1,0))
def face(x,X,y,Y,z,Z,r):return cq.Workplane('XY').box(X-x,Y-y,Z-z).edges('|Y').fillet(r).val().translate(((x+X)/2,(y+Y)/2,(z+Z)/2))
# Clear rear press-on access. Exterior lid is independent of the parked plug.
back=face(-157,-12,-191.5,-189,363,596,12)
lid=face(-157,-12,-207,-204.5,363,596,12)
perch=D.pop('1711-S25_perch')
for x0 in [-38,-20]:
 for z0 in [416,444]:
    key=str(x0)+'_'+str(z0)
    back=back.fuse(cy(x0,-204.5,-185,z0,5))
    back=back.cut(cy(x0,-206,-184,z0,1.85))
    lid=lid.cut(cy(x0,-208,-204,z0,4.1))
    perch=perch.cut(cy(x0,-188,-181,z0,1.85))
    N['J23_M3x30_'+key]=cap(x0,-z0,0,1.5,3,30,2.5,2.84).rotate((0,0,0),(1,0,0),90).translate((0,-204.5,2*z0))
    # captive nut would require a positive anti-turn feature, do not credit this as one
    N['J23_nut_'+key]=hexagon(x0,z0,0,2.4,5.5).cut(cz(x0,z0,-1,4,1.5)).rotate((0,0,0),(1,0,0),90).translate((0,-179.6,0))
# Shallow U-bay with a split right edge. Two open throats leave existing straight ends free.
f=face(-157,-12,-204.5,-191.5,363,596,12).cut(face(-154,-15,-205,-191,366,593,9))
for z0 in [376,495]:f=f.cut(box(-25,-10,-205,-191,z0-7,z0+10))
back=back.fuse(f)
for x0,z0 in [(-128,408),(-128,515),(-67,532),(-80,394),(-80,563),(-27,527)]:
 back=back.fuse(cy(x0,-204.5,-190,z0,4.4))
for x0,z0 in product([-126,-31],[392,568]):
    key=str(x0)+'_'+str(z0)
    # Common 4.6 x 5.7 insert package gauge. Retention holes intentionally not released.
    z0=z0 if x0==-31 else (z0 if z0<400 else 549)
    seat=cy(x0,-204.5,-190,z0,6).cut(cy(x0,-206,-194,z0,1.9),cy(x0,-205,-198.8,z0,2.3))
    back=back.fuse(seat)
    N['J23_insert_'+key]=cy(x0,-204.5,-198.8,z0,2.3).cut(cy(x0,-205,-197,z0,1.5))
    lid=lid.cut(cy(x0,-208,-203,z0,1.85))
    N['J23_cap_'+key]=cap(x0,-z0,0,1.5,3,10,2.5,2.84).rotate((0,0,0),(1,0,0),90).translate((0,-207,2*z0))
# Relief over solid interior. The remaining ribs are subject to deflection qualification.
for z0 in [438,496]:
    back=back.cut(face(-116,-69,-193,-188,z0-21,z0+21,8))
N.update(J23_perch=perch,J23_pan=back.clean(),J23_lid=lid)
check=[]
def clash(stage,k,q,obs):
 for j,o in obs.items():
    if k==j or not overlap(bb(q),bb(o)):continue
    n=vol(q.intersect(o))
    check.append(dict(stage=stage,key=k,other=j,mm3=n,release=0))
    if n>.0001:print('hit',stage,k,j,n)
for k,q in N.items():
    print(k,len(q.Solids()),q.isValid(),brief(q),round(vol(q),2))
    assert len(q.Solids())==1 and q.isValid()
    clash('park',k,q,D|N)
for r in [3.4,4.4]:
    clash('radial '+str(r),'J23_route',lumen(r),{k:q for k,q in (D|N).items()if k not in ('1706-S25_open_end','1703-S25_tail')})
for n in [1,5,12,22,38,62,91,120]:
    clash('open '+str(n),'J23_lid',lid.translate((0,-n,0)),{k:q for k,q in (D|N).items()if not k.startswith('J23_cap')})
for x0,z0 in list(product([-38,-20],[416,444]))+[(-126,392),(-126,549),(-31,392),(-31,568)]:
    clash('tool',str(x0)+'_'+str(z0),cy(x0,-306,-210,z0,3).fuse(cy(x0,-386,-306,z0,13)),D|N)
save('bay-pairs',check)
save_cad('bay',N);export('bay',N)
save('bay-register',[dict(id=k,mm3=vol(q),bounds=brief(q),grams=(vol(q)*(.00127 if k in ['J23_pan','J23_lid']else .0085 if k.startswith('J23_insert') else .00785) if k not in ['J23_route','J23_perch']else 'substitution'),release=0)for k,q in N.items()])
save('route-length',[dict(angle=math.degrees(t),source=original,new=path.Length(),min_R=45,upper=Z+45,back=X-45,release=0)])
