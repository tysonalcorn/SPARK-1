# SPDX-License-Identifier: MIT
from carrier import *
def make(d):
    p=read_gauge('saddles')|read_gauge('fairing')
    rows=[];tool={}
    for sign,side in [(1,'L'),(-1,'R')]:
        rail=flip(d[side+'_rail'],sign)
        tray=flip(p[side+'_tray'],sign)
        for x in [-41,57]:
            tag=side+'_post'+str(x)
            t=cub(x-21,x+21,128,140,151,179).fuse(cub(x-6,x+6,140,252,158,169))
            for y in [191,245]:
                t=t.fuse(cub(x-6,x+6,y-6,y+6,169,205))
                t=t.cut(zc(x,y,193,2,13))
                head=cq.Solid.makeCone(2,4,2,(x,y,205.8))
                cs=zc(x,y,195.8,2,10).fuse(head).cut(zc(x,y,206.7,1.25,2))
                tray=tray.cut(zc(x,y,204,2.25,5),cq.Solid.makeCone(2.25,4.65,2.4,(x,y,205.65)))
                p[tag+'_M4_'+str(y)]=flip(cs,sign)
                tool[tag+'_M4_tool'+str(y)]=flip(zc(x,y,207.8,2.6,146),sign)
            for a in [-15,15]:
                X=x+a
                t=t.cut(cy(X,127,171,3.3,15))
                rail=rail.cut(cy(X,112,171,3,17))
                p[tag+'_M6_'+str(a)]=flip(bolt(X,140,171,3,25,6,5,5),sign)
                tool[tag+'_M6_tool'+str(a)]=flip(cy(X,146,171,3.2,166),sign)
            p[tag]=flip(t.clean(),sign)
        p[side+'_rail']=flip(rail,sign)
        p[side+'_tray']=flip(tray,sign)
    print('rack position revised',flush=True)
    other={k:t for k,t in d.items()if not (k in p or k.startswith('W9_') and k.endswith(('sweep','crown','flash','heel_flash')))}
    compare('pre-relief',p,other,rows,True)
    clip={};counters=[]
    for side,sg in [('L',1),('R',-1)]:
        k='T8_L0_rear_'+side
        if k in other:
            b=other.pop(k)
            tr=b
            for x in [-41,57]:
                tr=tr.cut(flip(cub(x-23,x+23,127,141,150,180),sg),flip(cub(x-8,x+8,140,165,156.75,170.25),sg))
                for a in [-15,15]:tr=tr.cut(flip(cy(x+a,139,171,4,26),sg))
            clip[k]=tr
            counters.append(dict(id=k,old=b.Volume(),new=tr.Volume(),solids=len(tr.Solids())))
    save('relief',counters)
    p.update(clip)
    assembly('side_pack',p)
    assembly('rack_tools',tool,False)
    compare('seated',p,other,rows,True)
    fixed={k:b for k,b in p.items() if not k.endswith(('1290','space')) and 'cover' not in k}
    early={k:b for k,b in other.items() if not k.startswith(('P9','W9','T8','T9','S9_cap'))}
    compare('bench drivers',tool,early|fixed,rows)
    compare('late drivers',tool,other|fixed,rows)
    for sg,L in [(1,'L'),(-1,'R')]:
        sweep=flip(cub(-165,165,177,505,205.01,333),sg)
        compare('lateral draw fixture',{L:sweep},other|{k:v for k,v in fixed.items() if '_M4_' not in k and not k.endswith('_tray')},rows)
    save('rack_fit',rows)
    mass=[]
    for k,t in p.items():
        if k.endswith(('rail','space')) or k.startswith('T8'):continue
        kg=1.30 if '1290'in k else t.Volume()*1e-6*(1.27 if 'cover'in k else 7.85 if '_M'in k else 2.7)
        c=t.Center()
        mass.append(dict(id=k,kg=kg,x=c.x,y=c.y,z=c.z))
    save('rack_mass',mass)
    print('gross',sum(q['kg']for q in mass))
if __name__=='__main__':
    if (out/'alternate_floor.brep').exists():
        d=read_gauge('alternate_floor')
        for k in read_gauge('saddles')|read_gauge('fairing'):d.pop(k)
    else:d=read_gauge('bay_zone')
    make(d)
