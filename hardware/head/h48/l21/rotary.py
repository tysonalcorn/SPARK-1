"""Nominal path gauges, separate from model mass. Millimetres."""
from core import *
s=unpack('S43')
H=unpack('head')
p={k:q for k,q in s.items()if not k.startswith(('L20-','S43-spine'))}|H
Q={};out=[]
def examine(key,q,pool,mode='placed'):
    assert q.isValid(),key
    hits=[]
    for j,v in pool.items():
        if kbad(key,j) or not overlap(bb(q),bb(v)):continue
        h=vol(q.intersect(v))
        if h>1.e-5:hits.append((j,round(h,3)))
    if hits:print(mode,key,hits[:3],flush=True)
    out.append(dict(id=key,case=mode,n=len(pool),hits=len(hits),objects=str(hits),release=0))
def kbad(x,y):return x==y
# Catalogue body and split end registers. Exclude hardware inside ring.
Q['ME2131']=ring(6.35,17.5,794,852)
Q['rotor_skirt']=ring(6.35,15,852,858)
for sign in [-1,1]:
    y=sign*20
    t=box(-4,4,*sym(sign,12,21.5),792.5,794)
    Q['tab'+str(sign)]=bore(t,0,y,791,795,1.5).cut(box(-1.5,1.5,*sym(sign,20,22),791,795))
def tube(edges,p0,r):
    return cq.Workplane('XY',origin=p0).circle(r).sweep(cq.Wire.assembleEdges(edges)).val()
# Four bounded feed windows. Nominal paths stay fixed to the moving spindle.
for i,(x,y) in enumerate(station(1,4)):
    a=(x*11.6,y*11.6,858)
    b=(x*14.7,y*14.7,900)
    c=(x*14.7,y*14.7,926)
    d=(x*7.15,y*7.15,974)
    e=(x*7.15,y*7.15,984.7)
    def taper(a,b):
        h=b[2]-a[2]
        return cq.Edge.makeBezier([cq.Vector(*u)for u in [a,(a[0],a[1],a[2]+h/3),(b[0],b[1],a[2]+2*h/3),b]])
    Q['upper'+str(i)]=tube([taper(a,b),cq.Edge.makeLine(b,c),taper(c,d),cq.Edge.makeLine(d,e)],a,3.6)
# Stationary data and power leave the end face on opposite sides. External R40 turn.
for sign in (-1,1):
    x=sign*11.6
    y=sign*40
    a,b,c,d=(x,0,794),(x,0,783),(x,y,743),(x,sign*61,743)
    m=(x,y*(1-2**-.5),783-40*2**-.5)
    Q['lower'+str(sign)]=tube([cq.Edge.makeLine(a,b),cq.Edge.makeThreePointArc(b,m,c),cq.Edge.makeLine(c,d)],a,4.5)
    Q['termination'+str(sign)]=box(x-9.5,x+9.5,*sym(sign,61,103),734,752)
# Axial power and temperature lead gauges following a nominal tangent U-bend.
def stator(angle,r=35):
    a,b=(0,62,936.5),(0,62,940)
    c,d=(70,62,940),(70,62,861)
    v=tube([cq.Edge.makeLine(a,b),cq.Edge.makeThreePointArc(b,(r,62,940+r),c),cq.Edge.makeLine(c,d)],a,3.25)
    return v.rotate((0,0,0),(0,0,1),angle)
for angle in range(0,360,15):examine('motor gauge '+str(angle),stator(angle),p,'motor clock')
for a in [30,45,60,135,210,225,240,315]:
    q=stator(0).mirror('YZ').rotate((0,0,0),(0,0,1),a+120)
    examine('return gauge '+str(a+120),q,p|Q|{'first':stator(a)},'opposed turn for '+str(a))
for k,q in Q.items():examine(k,q,p|Q)
# Control. A plug carried straight out of the head bed isn't equivalent to the bent route.
examine('long axial exit',cz(11.6,0,706,794,7),p,'control')
for xx in [0,.25,.5,.75,1]:
    # Prefit stator with unrestrained tabs and both pigtails before inserting web.
    A={k:v for k,v in p.items()if k not in ('rotary_driver','output_cap','crown')and bb(v)[5]<=970.001}
    examine('tab travel '+str(xx),cz(xx,0,792.5,978,math.hypot(21.5,4)),A,'through bore')
# Connector through free crown, sequential upper feed. Not a closed-system disconnect.
for k in ['rotary_driver','crown','rotor_hub']:
    examine('axial plug',box(-9.5,9.5,-9,9,846,998),{k:p[k]},'plug past '+k)
for r in [35,45]:
    examine('stator axial turn '+str(r),cz(0,62,950.5,950.5+3.5+r+3.25,3.25),p,'prior high-seat control')
save('rotary',out)
save_cad('wire',Q)
print(len(out),len(Q))
