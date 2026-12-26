# SPDX-License-Identifier: MIT
"""Axial connector guards and a bolt-in bridge for checking package limits, mm."""
from common import *
ax=[-202,176]
def side(t,s):return t if s==1 else t.mirror("XZ")
def platform(v):
    a=upgrade(keep(v));del a['S25_perch']
    a.update({cleanup(k):q for k,q in loop().items()})
    return a
def driver(x):
    return zc(x,118,168.5,2.87,62.5).fuse(zc(x,118,231,11,55))
def shoe(x):
    # Stock relieved around both plug barrels. Do not infer holes in the motor.
    base=cub(x-52,x+52,115.2,125.2,14,149)
    base=base.fuse(cub(x-52,x+52,107,125.2,131,149)).clean()
    base=base.cut(cy(x,112,67.5,34,16),cub(x-26,x+26,104,127,122,151))
    for i,j in product([-1,1],repeat=2):
        base=base.cut(cy(x+40*i,114,67.5+30*j,3.3,15))
    for a in (x-41,x+41):
        base=base.fuse(zc(a,118,149,5.15,3)).cut(zc(a,118,133,3,22))
    return base.clean()
def motor(x):
    a=cy(x,125.2,67.5,57.5,73.8).fuse(cy(x,199,67.5,35,14.5),cub(x-24,x+24,136,191,111,147))
    return {'body':a.clean(),'head':cy(x,258.5,67.5,38,4.5),'tread':cy(x,213.5,67.5,67.5,45)}
def wire(x):
    # Axial mate. R45 to a downward free lead; endpoint is deliberately NOT a complete route.
    elbow=cq.Solid.makeTorus(45,4,(x,75,91.5),(1,0,0)).intersect(cub(x-6,x+6,24,75,91.5,145))
    return cy(x,75,136.5,10,61).fuse(elbow,zc(x,30,48,4,43.5)).clean()
def axial(x,r=11):return cy(x,50,136.5,r,86)
def rail(t):
    for p in [-54,-43,27,38]:t=t.fuse(zc(p,118,151.2,3,14.8))
    t=t.fuse(cub(-257,-192,108,128,149,169),cub(176,231,108,128,149,169))
    for x in ax:
        for p in (x-41,x+41):
            t=t.cut(zc(p,118,147,3.3,24),zc(p,118,162.5,5.6,9),zc(p,118,147,5.35,5.2))
    return t.clean()
def cap(x):
    # ISO 4762 M6x25 maximum head body. Keep thread at major size, socket as hex.
    socket=cq.Workplane('XY').center(x,118).polygon(6,5/math.cos(math.pi/6)).extrude(5).val().translate((0,0,165.5))
    return zc(x,118,137.5,3,25).fuse(zc(x,118,162.5,5,6)).cut(socket)
def pod(v):
    pts={k:t for k,t in v.items() if k.startswith('K29_') and 'rail'not in k}
    late={};ins={};rib={}
    for s,tag in [(1,'L'),(-1,'R')]:
        pts[tag+'_rail']=side(rail(v['K29_rail_L']),s)
        for x in ax:
            a=tag+('aft' if x<0 else 'fore')+'_'
            pts[a+'plate']=side(shoe(x),s)
            for name,t in motor(x).items():pts[a+name]=side(t,s)
            for j,i in enumerate([-1,1]):
                n=a+str(j);p=x+41*i
                pts[n+'_bolt']=side(cap(p),s)
                late[n+'_driver']=side(driver(p),s)
                pts[n+'_plug']=side(wire(x+i*11),s)
                ins[n+'_mate']=side(axial(x+i*11),s)
                for k in [-1,1]:
                    rib[n+'_face'+str(k)]=side(cy(x+40*i,33,67.5+30*k,5.5,82.2),s)
    return pts,late,ins,rib
if __name__=='__main__':
    v=body();m=platform(v);d,t,p,w=pod(v)
    # Test prior placements and retained original tab. Nominal only.
    log=[]
    for centre in [-174,-188,-192,-198,-202]:
        q=v['T8_L0_rear_L'];s=shoe(centre)
        log.append(dict(x=centre,overlap=intersect(s,q),gap=s.distance(q)))
    save('rear',log)
    assembly('pod',d);assembly('access',t|p|w,False)
    # Limit neighbors by height but not plan. Keep protected battery and wiring spaces.
    b={k:s for k,s in m.items() if dims(s)[2]<290}
    print(len(m),len(d),len(b),flush=True)
    rows=[]
    compare('fitted',d,b,rows,True)
    frame={k:s for k,s in d.items()if not k.endswith('_plug')}
    compare('early',t|w,frame,rows)
    compare('early_plug',p,frame,rows)
    compare('closed',t|w|p,b,rows)
    save('pairs',rows)
    save('support_mass',[dict(id=k,mm3=t.Volume(),x=t.Center().x,y=t.Center().y,z=t.Center().z,kg=t.Volume()*(7.85e-6 if k.startswith('K29_')or k.endswith('_bolt') else 2.7e-6))for k,t in d.items() if not k.endswith(('body','head','tread','plug'))])
    print('BOM',sum(float(r['kg'])for r in data('support_mass')))

