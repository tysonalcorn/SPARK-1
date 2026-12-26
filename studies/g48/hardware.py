# SPDX-License-Identifier: MIT
"""Asymmetric narrow pair. All dimensions in mm. Cold workshop fixtures only."""
from core import *
def vt(x,y,z,r,h):
    return zc(x,y,z,r,h)
def setbolt(x,y,z,l):
    # bottomed on flush datum z. Shank plus conical head. Nominal dimensional envelope only.
    return zc(x,y,z-l,2,l-2).fuse(cq.Solid.makeCone(2,4,2,(x,y,z-2))).cut(zc(x,y,z-1.25,1.3,1.7))
def fr(x,y,z,l):return setbolt(x,y,-z,l).mirror('XY')
def clear(t,x,y,z,down=True):
    def inv(s):return s if down else s.mirror('XY')
    z=z if down else -z
    return t.cut(inv(zc(x,y,z-3.1,2.25,5)),inv(cq.Solid.makeCone(2.25,4.75,2.5,(x,y,z-2.25))))

def layout():
    priorparts=read_gauge('retire')
    allparts={};cost=[];keys={};changes=[]
    for s,tag,top in [(1,'D',360),(-1,'U',300)]:
        d=top-300
        Y=328-d
        H=top+15
        # local plane y positive for all construction
        flip1=lambda b:flip(b,s)
        def put(k,a,mat='Al',kind='fixed',mass=None):
            a=flip1(a)
            assert a.isValid() and len(a.Solids())==1,(tag,k,len(a.Solids()))
            c=a.Center();q=tag+'_'+k
            allparts[q]=a
            if mass==None:mass=a.Volume()*dict(Al=2.7,steel=7.85,plastic=1.27)[mat]*1e-6
            cost.append(dict(id=q,kg=mass,x=c.x,y=c.y,z=c.z,mat=mat,group=kind))
        bed=cub(-194,257,170,Y+1,208,211)
        roof=cub(-194,257,170,Y+1,H,H+3)
        for x in [-47,47]:
            # unchanged root and metal register in G47 rail
            u=cub(x-21,x+21,128,140,151,179).fuse(cub(x-6,x+6,140,255,155,177),
                cub(x-6,x+6,170,255,177,198.5),cub(x-12,x+12,170,Y+1,198.5,208),cy(x,125,160,4,3)).clean()
            for a in [-15,15]:u=u.cut(cy(x+a,127,171,3.3,16))
            for y in [192,227, Y-21]:
                u=u.cut(zc(x,y,199.5,2,11))
                bed=clear(bed,x,y,211)
                put('bed%d_%d'%(x,y),setbolt(x,y,211,10),'steel')
            # independent tongue tied to the wing instead of the guide
            z=203.25
            b=cub(x-11,x+11,Y+1,Y+10,199,223).fuse(cy(x+6,Y-2,z,2,3)).clean()
            b=b.cut(cy(x-4,Y,z,2.2,12),cy(x-4,Y+6,z,3.9,6))
            u=u.cut(cy(x+6,Y-2.5,z,2.2,4),cy(x-4,Y-10,z,2,12))
            put('toe'+str(x),b,'steel','backup')
            put('toe_M4_'+str(x),bolt(x-4,Y+6,z,2,14,4,3.5,3),'steel','backup')
            keys[tag+'toe'+str(x)]=flip1(cy(x-4,Y+10,z,3.1,150))
            put('wing'+str(x),u)
        for j,(x,inner) in enumerate([(-188.5,-174),(251.5,237)]):
            outer=x-5.5 if not j else x+5.5
            b=cub(x-5.5,x+5.5,170,Y+1,211,229).fuse(cub(min(outer,inner),max(outer,inner),170,Y+1,219.75,225),
            cub(x-1.25,x+1.25,170,Y+1,225,H-10),cub(x-5.5,x+5.5,170,Y+1,H-10,H)).clean()
            for y in [180,(180+Y-19)/2,Y-19]:
                n=str(j)+'_'+str(y)
                bed=clear(bed,x,y,208,False);roof=clear(roof,x,y,H+3)
                b=b.cut(zc(x,y,210,2,10),zc(x,y,H-9,2,11))
                put('base_M4_'+n,fr(x,y,208,10),'steel')
                put('deck_M4_'+n,setbolt(x,y,H+3,10),'steel')
            # horizontal guide-end stop with antirotation register
            b=b.cut(cy(x,Y-13,216,2.5,16),cy(x,Y-2.5,225,1.7,4))
            q=cub(-194,-159,Y+1,Y+10,211,229) if not j else cub(222,257,Y+1,Y+10,211,229)
            q=q.fuse(cy(x,Y-2,225,1.5,3)).cut(cy(x,Y,216,2.75,12),cy(x,Y+5,216,4.65,6))
            put('latch'+str(j),q,'steel','primary')
            put('latch_M5_'+str(j),bolt(x,Y+5,216,2.5,16,5,4.25,4),'steel','primary')
            keys[tag+'lock'+str(j)]=flip1(cy(x,Y+10,216,3.1,147))
            # rear integral capture extended from guide with 0.5 mm setback
            q0=(-194,-145) if not j else (190,257)
            b=b.fuse(cub(*q0,169,171.5,211,229)).clean()
            # actual mount pads behind shell, solid returns to the guides
            for h in [240,H-6]:
                # positive blind boss depth 13
                b=b.fuse(cub(x-5,x+5,Y-13,Y+9.6,h-5,h+5)).clean().cut(cy(x,Y-3,h,2,17))
            put('guide'+str(j),b)
        put('floor',bed)
        # cassette with captured side stops beneath insulated feet
        tray=cub(-180,243,172,Y,211,214)
        for j,x in enumerate([-121,89]):
            lid=cub(x-15,x+15,172,Y,top+5,top+9)
            for i,y in enumerate([176,Y-4]):
                q=cub(x-15,x+15,y-4,y+4,214,top+5)
                if i:
                    q=q.fuse(cub(x-15,x+15,Y,Y+7,262,292)).clean().cut(cy(x,Y-5,277,3,13))
                for dx in [-8,8]:
                    xx=x+dx;label=str(j)+str(i)+'_'+str(dx)
                    q=q.cut(zc(xx,y,213,1.5,10),zc(xx,y,top-4,1.5,10))
                    lid=lid.cut(zc(xx,y,top+4,1.7,6))
                    tray=tray.cut(zc(xx,y,210,1.7,5),cq.Solid.makeCone(3.5,1.6,1.9,(xx,y,211)))
                    put('M3top'+label,zc(xx,y,top-1,1.5,10).fuse(zc(xx,y,top+9,2.75,3)).cut(zc(xx,y,top+10.5,1.3,2)),'steel','car')
                    put('M3base'+label,zc(xx,y,212.7,1.5,8.3).fuse(cq.Solid.makeCone(3.2,1.5,1.7,(xx,y,211))),'steel','car')
                put('strap'+str(j)+str(i),q,'Al','car')
            put('bridge'+str(j),lid,'Al','car')
            put('upperpad'+str(j),cub(x-15,x+15,180,Y-8,top,top+5),'pad','car',.025)
        # lateral keepers as integral ribs
        tray=tray.fuse(cub(-174,-169,181,Y-9,214,246),cub(137,143,181,Y-9,214,246)).clean()
        put('sled',tray,'Al','car')
        put('pad',cub(-166,134,180,Y-8,214,220),'pad','car',.075)
        put('B30',cub(-166,134,180,Y-8,220,top),'OEM','car',6.)
        # D requires stacked connector keepouts in new roll. U retains G47 raised boots.
        for n,z,x,X in [('SB50',249,152,193),('XT60',249 if s<0 else 301,202 if s<0 else 152,231 if s<0 else 181)]:
            put(n,cub(x,X,228 if s<0 else 201,Y-16,z,z+27),'harness','car',.12 if n=='SB50' else .05)
        put('tail',cub(143,232,179,226 if s<0 else 199,222,295 if s<0 else 336),'harness','car',.12)
        if s>0:
            shelf=cub(-139,202,173,273,424,427)
            for j,x in enumerate([-135,198]):
                b=cub(x-4,x+4,173,273,H+3,424)
                for z in [396,416]:b=b.cut(cy(x,259,z,2,15))
                for y in [185,248]:
                    b=b.cut(zc(x,y,377,2,11),zc(x,y,415,2,12))
                    roof=clear(roof,x,y,375,False);shelf=clear(shelf,x,y,427)
                    put('rackbase%d_%d'%(j,y),fr(x,y,375,10),'steel')
                    put('racktop%d_%d'%(j,y),setbolt(x,y,427,10),'steel')
                put('rack'+str(j),b)
            put('thermal',shelf)
            put('isolator',cub(-120,117,173,273,378,381),'pad','fixed',.1)
            M={a['key']:a for a in source('dims')if a['case']=='A'}
            for n in ['AM','AMends','DC24','DC24ends']:
                t=priorparts[n].translate((0,-23,47 if n.startswith('AM')else 18))
                put(n,t,'control','fixed',float(M[n]['kg']))
        put('roof',roof)
    assembly('hardware',allparts)
    assembly('keys',keys,False)
    save('hardware_mass',cost)
    rec=[]
    compare('cassette',allparts,read_gauge('neighbors'),rec,True)
    compare('key without covers',keys,allparts|read_gauge('neighbors'),rec)
    save('metal_fit',rec)
if __name__=='__main__':layout()
