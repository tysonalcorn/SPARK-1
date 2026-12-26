# SPDX-License-Identifier: MIT
"""Paired split pods. Four removable base sectors and independent upper vent cowl."""
from foundation import *
def dish(x,X,y,Y,z,Z,r,h):
    t=cq.Workplane(obj=cub(x,X,y,Y,z,Z)).edges('|Y').fillet(r)
    return t.faces('>Y').edges().fillet(h).val()
def low():
    t=dish(-217,280,172,355,167,340,47,20)
    t=t.cut(dish(-214.4,277.4,164,352.4,169.6,337.4,44.4,17.4),cub(-255,300,135,380,101,197.5)).clean()
    # Recessed racetrack field and real raised stripe in molded geometry. No separate floating appliques.
    def field(x,X,y,Y,z,Z,r):
        return cq.Workplane(obj=cub(x,X,y,Y,z,Z)).edges('|Y').fillet(r).val()
    badge=field(-139,198,354.7,356.8,242,295,23).cut(field(-135,194,354,358,246,291,20))
    for x,X in [(-139,13),(50,198)]:
        badge=badge.fuse(field(x,X,354.8,355.9,262,273,5))
    t=t.fuse(badge).clean()
    return t
def upper():
    # Upper thermal reservation. Retain all original control cases. Enclosure is open on the inboard plane.
    t=dish(-168,216,173,321,274,472,52,14).cut(dish(-165.4,213.4,164,318.4,277,469.4,49.4,11.4),cub(-240,285,136,365,200,340.8)).clean()
    # Actual rounded convection slots, no dust or finger safety rating.
    for i in range(8):
        X=-100+i*34
        t=t.cut(cq.Workplane(obj=cub(X,X+7,316,326,378,421)).edges('|Y').fillet(3).val())
    return t
def pilot(x,z,r,y,Y):return cy(x,y,z,r,Y-y)
def build(v):
    add={};tool={};records=[];fixed={};viz=[]
    # Face bar behind each cover, keyed gate toe below. Support by metal only.
    dish0=low()
    for s,tag in [(1,'D'),(-1,'U')]:
        move=lambda b:flip(b,s)
        g={};t=dish0
        if s==1:
            t=t.cut(cub(-157,205,165,319,330,343))
        bar=cub(-194,257,337,349,306,317)
        for j,(x,X) in enumerate([(-188.5,-168),(251.5,232)]):
            label=tag+'0post'+str(j)
            a=move(v[label])
            bar=bar.cut(pilot(x,312,2.25,336,351),pilot(x,312,3.9,345,350))
            a=a.cut(pilot(x,312,2,326,338))
            g[label]=a
            g[tag+'beam_screw'+str(j)]=bolt(x,345,312,2,16,4,3.5,3)
            k=tag+'0lock'+str(j)
            toe=move(v[k])
            toe=toe.fuse(cub(X-5,X+5,342,351,220,231)).clean().cut(pilot(X,225,2,335,353))
            g[k]=toe
        for j,(x,z) in enumerate([(-168,225),(-142,312),(5,312),(58,312),(204,312),(232,225)]):
            a=z==312
            if a:bar=bar.fuse(cub(x-5,x+5,348,351,307,317)).cut(pilot(x,z,2,339,352))
            t=t.fuse(cy(x,351,z,5.4,3)).cut(cy(x,350,z,2.35,8))
            k=tag+'lid_M4_'+str(j)
            g[k]=bolt(x,355,z,2,14,2.2,3.8,2.5)
            tool[k+'_tool']=move(pilot(x,z,3,357.2,479))
        g[tag+'face_bar']=bar.clean()
        for nm,x,X in [('aft',-240,30.8),('fore',32.2,290)]:
            g[tag+nm+'_cover']=t.intersect(cub(x,X,135,380,150,360)).clean()
        add.update({k:move(q) for k,q in g.items()})
    top=upper()
    for idx,x in enumerate([-145,197]):
        n='AMrisers'+str(idx)
        root=v[n]
        lug=cub(x-5,x+5,286,317,334,395)
        b=root.fuse(lug).clean()
        for z in [352,382]:
            b=b.cut(cy(x,305,z,2,14))
            top=top.fuse(cy(x,317,z,5,3.5)).cut(cy(x,316,z,2.35,9))
            n1=n+'_M4_'+str(z)
            add[n1]=bolt(x,321,z,2,14,2.2,3.8,2.5)
            tool[n1]=cy(x,323.2,z,3,100)
        add[n]=b
    for nm,x,X in [('aft',-180,23.3),('fore',24.7,226)]:
        add['Dtop_'+nm+'_cowl']=top.intersect(cub(x,X,140,350,325,487))

    for k,p in add.items():
        assert p.isValid() and len(p.Solids())==1,(k,len(p.Solids()))
        density=1.27 if k.endswith(('cover','cowl'))else 7.85 if ('M4' in k or 'screw'in k or 'lock'in k) else 2.7
        for coef,b in [(1,p)]+([(-1,v[k])] if k in v else []):
            c=b.Center()
            viz.append(dict(id=k,sign=coef,density=density,kg=coef*density*1e-6*b.Volume(),x=c.x,y=c.y,z=c.z))
    save('shell_delta',viz)
    assembly('pod',add)
    print('solid kg',sum(r['kg']for r in viz))
    for k,t in v.items():
        if k in add:continue
        a=dims(t)
        if a[5]>=164 and a[2]<=475 and (a[4]>165 or a[1]<-165):fixed[k]=t
    compare('shell',add,fixed,records,True)
    compare('skin tools',tool,fixed|add,records)
    save('skin_fit',records)
    export('pod_neighbors',fixed)
    export('lower',v|add)
if __name__=='__main__':build(read_gauge('exposed'))
