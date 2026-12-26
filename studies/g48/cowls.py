# SPDX-License-Identifier: MIT
"""Narrow cowl and load-independent fasteners. G47 service revision carried through."""
from core import *
def dish(x,X,y,Y,z,Z,r,h):
    t=cq.Workplane(obj=cub(x,X,y,Y,z,Z)).edges('|Y').fillet(r)
    return t.faces('>Y').edges().fillet(h).val()

def protect():
    add={};tooling={};grams=[];recs=[]
    ref=read_gauge('hardware')
    def put(k,t,density):
        assert t.isValid()and len(t.Solids())==1,k
        c=t.Center();add[k]=t
        grams.append(dict(id=k,kg=t.Volume()*density*1e-6,x=c.x,y=c.y,z=c.z,mat=str(density),group='cover'))
    for s,p,T in [(1,'D',360),(-1,'U',300)]:
        Y=628-T
        F=Y+12.7
        S=lambda q:flip(q,s)
        t=dish(-217,280,170,F,166,T+26,37,11)
        t=t.cut(dish(-214.4,277.4,145,F-2.6,168.6,T+23.4,34.4,8.4),cub(-234,292,136,400,123,197.5))
        if p=='D':
            t=t.cut(cub(-159,213,163,276,377,406))
        def field(x,X,y,A,z,Z,r):return cq.Workplane(obj=cub(x,X,y,A,z,Z)).edges('|Y').fillet(r).val()
        z=268+(T-300)*.48
        bead=field(-138,198,F-.4,F+1.7,z-25,z+25,22).cut(field(-134,194,F-1,F+2.2,z-21,z+21,18))
        t=t.fuse(bead,field(-116,11,F-.3,F+.85,z-5,z+5,4.6),field(50,176,F-.3,F+.85,z-5,z+5,4.6)).clean()
        for j,x in enumerate([-188.5,251.5]):
            lab=p+'_guide'+str(j)
            q=S(ref[lab])
            for h in [240,T+9]:

                t=t.fuse(cy(x,Y+9.6,h,5.1,2.5)).cut(cy(x,Y+8,h,2.35,10))
                n=p+'_M4shell'+str(j)+'_'+str(h)
                put(n,S(bolt(x,F,h,2,14,2.2,3.8,2.5)),7.85)
                tooling[n+'_key']=S(cy(x,F+2.2,h,3.1,158))

        for segment,x,X in [('aft',-225,30.8),('fore',32.2,285)]:
            put(p+'_'+segment+'_lid',S(t.intersect(cub(x,X,140,382,148,391)).clean()),1.27)
    # The converter and controller roof is separate and vents on the D side
    top=dish(-169,227,171,280,353,477,29,5)
    top=top.cut(dish(-166.4,224.4,141,277.4,355.6,474.4,26.4,2.4),cub(-202,247,128,320,311,387.5))
    for i in range(9):
        x=-105+i*35
        top=top.cut(cq.Workplane(obj=cub(x,x+6,275,285,411,451)).edges('|Y').fillet(2.8).val())
    for x in [-135,198]:
        for z in [396,416]:
            top=top.fuse(cy(x,273,z,4.6,5.5).intersect(cub(x-6,x+6,270,282,387.5,428))).cut(cy(x,272,z,2.4,12))
            k='tower_M4'+str(x)+'_'+str(z)
            put(k,bolt(x,280,z,2,16,2.2,3.8,2.5),7.85)
            tooling[k+'_key']=cy(x,282.2,z,3,115)
    for segment,x,X in [('aft',-225,21.8),('fore',23.2,285)]:
        put('tower_'+segment+'_lid',top.intersect(cub(x,X,140,320,357,484)).clean(),1.27)
    assembly('covers',add)
    save('cover_mass',grams)
    v=read_gauge('neighbors')|{k:q for k,q in ref.items() if k not in add}
    compare('seat',add,v,recs,True)
    compare('keys',tooling,v|add,recs)
    save('cover_fit',recs)
    export('installed',ref|add)
if __name__=='__main__':protect()
