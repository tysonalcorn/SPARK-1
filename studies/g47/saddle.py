# SPDX-License-Identifier: MIT
"""First-stage pods. Two mounted beam lines and a replaceable slide box on each side. Millimetres."""
from foundation import *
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
def rebuild():
    g=read_gauge('A')
    d=read_gauge('floor')
    cond={};allchanges={};tools={};early={};dm=[]
    for sg,label,p in [(1,'L','D'),(-1,'R','U')]:
        q={};st={};se={}
        flip1=lambda s:flip(s,sg)
        rail=flip1(d[label+'_rail'])
        k='T8_L0_rear_'+label
        cover=flip1(d[k])
        bed=cub(-194,257,170,339,208,211)
        deck=cub(-194,257,170,337,317,320)
        for x in [-47,47]:
            tag=p+'wing'+str(x)
            shoe=cub(x-21,x+21,128,140,151,179)
            web=cub(x-6,x+6,140,255,155,177)
            block=cub(x-6,x+6,170,255,177,198.5)
            beam=cub(x-12,x+12,170,336,198.5,208)
            # Ø8 locating boss. Pressure seat at Y128. Arm can be offered before rear trim.
            u=shoe.fuse(web,block,beam,cy(x,125,160,4,3)).clean()
            rail=rail.cut(cy(x,124.6,160,4.15,4))
            for a in [-15,15]:
                X=x+a
                u=u.cut(cy(X,127,171,3.3,16))
                rail=rail.cut(cy(X,112,171,3,17))
                q[tag+'_root'+str(a)]=bolt(X,140,171,3,25,6,5,5)
                se[tag+'_driver'+str(a)]=cy(X,146,171,3.2,170).fuse(cy(X,316,171,15,85))
            for y in [192,238,312]:
                # short M4 x10 reaches only 7 into the wing
                bed=clear(bed,x,y,211)
                u=u.cut(zc(x,y,199.5,2,11))
                q[tag+'_bed'+str(y)]=setbolt(x,y,211,10)
                st[tag+'_bedKey'+str(y)]=zc(x,y,211,2.5,146)
            q[tag]=u
            if x<0:
                cover=cover.cut(cub(x-7.5,x+7.5,138,170,153.5,178.5))
        q[k]=cover
        q[label+'_rail']=rail
        tray=cub(-181,244,175,325,211,214)
        for j,(lo,hi,inner,boltX) in enumerate([(-194,-183,-176.5,-188.5),(246,257,240.5,251.5)]):
            name=p+'0post'+str(j)
            # Custom continuous side guide, an undercut for positive uplift capture.
            guide=cub(lo,hi,170,337,211,223).fuse(cub(min(lo,inner),max(hi,inner),170,337,215.25,223))
            guide=guide.fuse(cub(lo,hi,170,337,307,317),cub(boltX-1.25,boltX+1.25,170,337,223,307)).clean()
            guide=guide.cut(cy(boltX,321,217,2.5,17))
            for y in [181,251,325]:
                key=name+'_'+str(y)
                bed=clear(bed,boltX,y,208,False)
                deck=clear(deck,boltX,y,320)
                guide=guide.cut(zc(boltX,y,209,2,11),zc(boltX,y,308,2,10))
                q[key+'up']=fr(boltX,y,208,10)
                q[key+'down']=setbolt(boltX,y,320,10)
                st[key+'_up']=zc(boltX,y,120,2.5,88)
                st[key+'_down']=zc(boltX,y,320,2.5,119)
            q[name]=guide
            # Captive corner toe and independent access from outside. Geometric bolts, no anti-rotation credit.
            a,b=((-194,-157) if j==0 else(220,257))
            u1,v1=((-174,-157) if j==0 else(220,239))
            gate=cub(a,b,337,343,211,233).fuse(cub(u1,v1,325.8,337,211,233)).clean().cut(cy(boltX,335,217,2.75,10))
            q[p+'0lock'+str(j)]=gate
            q[p+'gateM5_'+str(j)]=bolt(boltX,343,217,2.5,16,5,4.25,4)
            st[p+'gateK_'+str(j)]=cy(boltX,348,217,2.6,95)
        # The pack, absorptive pads, harness reserve and F2/SB gauge names remain in the imported group.
        for j,x in enumerate([-121,89]):
            top=flip1(g[p+'0crown'+str(j)])
            for ix,y in enumerate([177.5,322.5]):
                tag=p+'0tie'+str(j)+str(ix)
                t=flip1(g[tag])
                for m in [-8,8]:
                    X=x+m
                    # M3 through 5 mm bar width gives only 1mm edge. Require stack review.
                    t=t.cut(zc(X,y,213,1.5,10),zc(X,y,298,1.5,11))
                    top=top.cut(zc(X,y,306,1.7,6))
                    tray=tray.cut(zc(X,y,210,1.7,5),cq.Solid.makeCone(3.5,1.6,1.9,(X,y,211)))
                    q[tag+'bolt'+str(m)]=zc(X,y,301,1.5,10).fuse(zc(X,y,311,2.75,3)).cut(zc(X,y,312.5,1.3,2))
                    q[tag+'flat'+str(m)]=zc(X,y,212.7,1.5,8.3).fuse(cq.Solid.makeCone(3.2,1.5,1.7,(X,y,211)))
                q[tag]=t
            q[p+'0crown'+str(j)]=top
        q[p+'0tray']=tray
        q[p+'0bed']=bed
        q[p+'0deck']=deck
        cond.update({k:flip1(b)for k,b in q.items()})
        tools.update({k:flip1(b)for k,b in st.items()})
        early.update({k:flip1(b)for k,b in se.items()})
    for k,b in cond.items():
        if not b.isValid()or len(b.Solids())!=1:print('issue',k,b.isValid(),len(b.Solids()))
    assembly('box',cond)
    assembly('tools',tools|early,False)
    checks=[]
    refs=d|g
    # Take off legacy cap surfaces for the actual armored cover to follow.
    rm=['Dface','Dcap','Uface','Ucap']
    keep={k:t for k,t in refs.items()if k not in cond and k not in rm}
    nearby={k:t for k,t in keep.items()if dims(t)[2]<340 and dims(t)[5]>141}
    compare('box',cond,nearby,checks,True)
    compare('exterior tool',early|tools,keep|cond,checks)
    bench={k:b for k,b in cond.items()if any(s in k for s in ['wing','_rail','bed','post','deck'])}
    compare('root before shell',early,bench,checks)
    base={k:b for k,b in bench.items()if not ('deck'in k or k.endswith('down'))}
    compare('bed before roof',{k:b for k,b in tools.items()if '_down'not in k},base,checks)
    compare('roof before power',{k:b for k,b in tools.items()if '_down'in k},bench,checks)
    save('beam_fit',checks)
    for k,t in cond.items():
        mat='steel'if any(w in k for w in ['gateM5','_root','_bed','up','down','bolt','flat'])else 'skin'if k.startswith('T8_')else 'alu'
        rate={'steel':7.85,'alu':2.70,'skin':1.27}[mat]*1e-6
        def change(s,n):
            c=s.Center()
            dm.append(dict(id=k,sgn=n,material=mat,kg=n*rate*s.Volume(),x=c.x,y=c.y,z=c.z))
        change(t,1)
        if k in refs:change(refs[k],-1)
    save('beam_mass',dm)
    print('signed',sum(v['kg']for v in dm))
    export('exposed',keep|cond)
if __name__=='__main__':rebuild()
