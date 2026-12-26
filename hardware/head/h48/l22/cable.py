"""Nominal path gauges, separate from model mass. Millimetres."""
from core import *
p=unpack('vehicle')
desk=unpack('bench')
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
    b=(x*12.4,y*12.4,896)
    c=(x*12.4,y*12.4,922)
    d=(x*7.15,y*7.15,974)
    e=(x*7.15,y*7.15,984.7)
    def taper(a,b):
        h=b[2]-a[2]
        return cq.Edge.makeBezier([cq.Vector(*u)for u in [a,(a[0],a[1],a[2]+h/3),(b[0],b[1],a[2]+2*h/3),b]])
    Q['upper'+str(i)]=tube([taper(a,b),cq.Edge.makeLine(b,c),taper(c,d),cq.Edge.makeLine(d,e)],a,3.45)
# Stationary data and power leave the end face on opposite sides. External R40 turn.
for sign in (-1,1):
    x=sign*11.6
    y=sign*40
    a,b,c,d=(x,0,794),(x,0,783),(x,y,743),(x,sign*61,743)
    m=(x,y*(1-2**-.5),783-40*2**-.5)
    Q['lower'+str(sign)]=tube([cq.Edge.makeLine(a,b),cq.Edge.makeThreePointArc(b,m,c),cq.Edge.makeLine(c,d)],a,4.5)
    Q['termination'+str(sign)]=box(x-9.5,x+9.5,*sym(sign,61,103),734,752)

# Four discrete gauge exits from solder reserve. Angles and bundle diameters unconfirmed.
for i in range(4):
    y=(i-1.5)*6.5
    a=(41,y,912);b=(41,y,908);c=(54,y,895);d=(78,y,895)
    Q['motor'+str(i)]=tube([cq.Edge.makeLine(a,b),cq.Edge.makeThreePointArc(b,(54-13/2**.5,y,908-13/2**.5),c),cq.Edge.makeLine(c,d)],a,2.55)
for k,q in Q.items():examine(k,q,p|Q)
examine('old tab through new shaft',cz(0,0,792,985,math.hypot(21.5,4)),{k:v for k,v in p.items()if k in ['rotor','inner_clamp']},'adverse')
examine('straight drop',cz(11.6,0,706,794,7),p,'adverse')
# Down from below before the long shaft is in place. Trial connector gauges.
for n in [0,1,2]:
    for k in ['crown','inner_clamp','rotor','rotary_driver']:
        examine('plug offset '+str(n),box(n-9.5,n+9.5,-9,9,816,998),{k:p[k]},'plug '+k)
for y in [0,16,30]:
    # Nominal radial access to four M3 screws before the collar, check surrounding vehicle walls.
    for i in range(4):
        a=45+90*i+y
        q=cx(15.5,135,0,855.5,2.5).rotate((0,0,0),(0,0,1),a)
        examine('M3 drive angle '+str(a),q,p,'radial')
# Route the two tabletop leads across the front service slot, inside the 873 to 894 interval.
R={}
for s in [-1,1]:
    y=s*5.5
    a=(0,y,984.7);b=(0,y,923.5);c=(40,y,883.5);d=(225 if s>0 else 170,y,883.5)
    R['bench_cable'+str(s)]=tube([cq.Edge.makeLine(a,b),cq.Edge.makeThreePointArc(b,(40-40/2**.5,y,923.5-40/2**.5),c),cq.Edge.makeLine(c,d)],a,4.4)
    R['plug'+str(s)]=box(225,267,y-9.5,y+9.5,874.5,892.5) if s>0 else box(170,212,y-4.9,y+4.9,878,889)
for k,q in R.items():examine(k,q,desk|R,'table')
for shift in [0,1,1.6,3,5]:
    examine('RJ gauge '+str(shift),box(39,214,-9.5,9.5,874.5+shift,892.5+shift),{k:q for k,q in desk.items()if not k.startswith(('saddle_M3','cable_'))},'feed before saddle')
for n in [0,1,2,3]:
    examine('RJ offset '+str(n),box(n-9.5,n+9.5,-9,9,902,986),desk,'vertical final')
    examine('RJ offset '+str(n),box(n-9.5,n+9.5,-9,9,902,986),{k:q for k,q in desk.items() if not k.startswith('split')},'vertical before seal')
for a in [45,135,225,315]:
    q=cx(15.5,135,0,855.5,2.5).rotate((0,0,0),(0,0,1),a)
    examine('M3 drive angle '+str(a),q,{k:v for k,v in p.items() if k in ['rotary_driver','rotor','housing']},'preassembled')
for t in [0,.25,.35,.55]:
    examine('slot offset '+str(t),p['fork'].translate((t,0,0)),Q,'antirotation')
save('wire-check',out)
save_cad('rotary',Q)
save_cad('exit',R)
print('cable rows',len(out),len(Q),len(R))
