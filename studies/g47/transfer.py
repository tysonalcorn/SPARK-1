# SPDX-License-Identifier: MIT
"""Detached workshop cranked receiver mock-up. Spring lock and second fixture are qualification requirements."""
from foundation import *
def shoe(i,x,drop):
    k=('backup'if i else 'main')+str(x)
    z=210.75-drop
    # Lowered lead-in for entering a separately supported fixture.
    poly=[(341,z-20),(630,z-20),(630,z),(352,z),(341,z-1.5)]
    t=cq.Workplane('YZ',origin=(x-12,0,0)).polyline(poly).close().extrude(24).val()
    v={k+'_rail':t,k+'_end':cub(x-12,x+12,610,620,z,z+22)}
    for y in [380,558]:
        a=cub(x-12,x+12,y,y+24,0,z-20)
        v[k+'post'+str(y)]=a
    return v
def jig():
    v={};w={}
    for i,x in enumerate([49,83]):
        for s in [-1,1]:v.update(shoe(i,x*s,.50*i))
    # Separate lateral keeper rails. Uprights on outboard side are independent anchor reservations.
    for i,(x,X,a,b) in enumerate([(-195,-184,-195,-177),(247,258,241,258)]):
        v['capture'+str(i)]=cub(x,X,355,605,195,226).fuse(cub(a,b,355,605,216,226)).clean()
        for y in [385,560]:v['cap%dleg%d'%(i,y)]=cub(x,X,y,y+24,0,195)
    v['block']=cub(-66,34,638,660,240,314).cut(cy(-16,637,277,6,26))
    for x in [-55,23]:v['anchor'+str(x)]=cub(x-11,x+11,638,660,0,240)
    # M12 x 1.75 thread represented at OD. Collars are positive shoulders conceptually, not a bearing specification.
    w['screw']=cy(-16,327,277,6,365).fuse(cy(-16,327,277,12,8.75),cy(-16,363.25,277,12,7.75))
    disk=cy(-16,371,277,30,8).cut(cy(-16,370,277,6,10))
    for j in range(12):
        a=j*math.pi/6
        disk=disk.cut(cy(-16+20*sin(a),370,277+20*cos(a),2.75,12))
    w['index']=disk;w['lockcheck']=cy(4,352,277,2.5,32).fuse(cy(4,384,277,5,7))
    w['crosshead']=cub(-136,104,336,363,265,289).cut(cy(-16,334,277,6.25,35),cy(4,350,277,2.5,15))
    for x in [-121,89]:
        w['crosshead']=w['crosshead'].cut(cy(x,334,277,3.3,35))
        w['coupling'+str(x)]=bolt(x,363,277,3,36,6,5,5)
    return v,w
def payload(k,label):
    return k.startswith(label+'0')and k[2:].startswith(('pack','pad','tray','XT','SB','crown','tie','top','tail','fence'))
def loadpoints(xp):
    # Two force introduction points face outward on each cassette. Keep threaded seats away from cell boundary.
    add={};delta=[]
    for sg,p in [(1,'D'),(-1,'U')]:
        for j,x in enumerate([-121,89]):
            key=p+'0tie'+str(j)+'1'
            v=flip(xp[key],sg)
            t=v.fuse(cub(x-15,x+15,325,336,263,291)).cut(cy(x,325,277,3,13)).clean()
            add[key]=flip(t,sg)
            for q,s in [(xp[key],-1),(add[key],1)]:
                c=q.Center()
                delta.append(dict(id=key,sign=s,kg=s*q.Volume()*2.7e-6,x=c.x,y=c.y,z=c.z))
    save('pull_delta',delta)
    assembly('draw_lugs',add)
    return add
def run():
    e=read_gauge('box')
    d=read_gauge('A')
    raw=d|e
    add=loadpoints(e)
    v,w=jig()
    assembly('receiver',v|w)
    rows=[];paths=[];mass=[]
    for p,s in [('D',1),('U',-1)]:
        # Common fixture mirrored for U-side.
        mobile={k:flip(t,s)for k,t in (raw|add).items()if payload(k,p)}
        fixed={k:flip(t,s)for k,t in (raw|add).items()if (k.startswith(p+'0')or k.startswith(p+'wing'))and k not in mobile}
        remain={k:t for k,t in fixed.items()if 'lock'not in k}
        compare(p+'stationary',v,fixed,rows,True)
        compare(p+'couple before release',w,fixed|mobile|v,rows,True)
        export('loaded_'+p,v|w|fixed|mobile)
        compare(p+'pull seats',{k:t for k,t in mobile.items()if k in add},fixed|{k:t for k,t in mobile.items()if k not in add},rows)
        mg=0;moment=[0,0,0];ledger={q['key']:q for q in inp('dims')if q['case']=='A'}
        for k,b in mobile.items():
            if k in ledger and k not in e:kg=float(ledger[k]['kg'])
            else:kg=b.Volume()*(7.85e-6 if ('flat'in k or 'bolt'in k) else 2.70e-6)
            c=b.Center()
            mass.append(dict(id=k,kg=kg,x=c.x,y=c.y*s,z=c.z))
            mg+=kg
            moment=[u+kg*i for u,i in zip(moment,[c.x,c.y,c.z])]
        x,y,z=[t/mg for t in moment]
        # Projected width capture clearance is checked analytically and with BREP tests at key stations.
        print(p,'payload kg',mg,'xyz',x,y,z)
        obstacles=remain|v
        for travel in [0,10,50,85,100,150,177,205,240]:
            seq=[]
            cart={k:b.translate((0,travel,0))for k,b in (mobile|w).items()}
            compare(p+'stroke'+str(travel),cart,obstacles,seq)
            rows.extend(seq)
            for loss in ['intact','main','backup','both']:
                edge=339 if loss=='both' else 610
                span=83 if loss=='main' else 49
                paths.append(dict(side=p,travel=travel,lost=loss,kg=mg,CGy=y+travel,span=span,lat=span-abs(x),edge=edge,
                 support=min(325+travel,edge)-y-travel,turns=travel/1.75,collisions=sum(q['hit']for q in seq)))
    save('cart_mass',mass)
    save('transfer',paths);save('fixture_check',rows)
if __name__=='__main__':run()
