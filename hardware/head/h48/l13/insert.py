"""Local insert retention, separate nonproduction print coupon and tool study."""
from core import *
def trial():
    p,m,w=source()
    panel={k:q for k,q in p.items()if w[k]=='upper'}
    scene=Scene(panel)
    out=[];mods={}
    for k,nut in panel.items():
        if not k.startswith('H9_skin_nut_'):continue
        x,y,z=nut.Center().toTuple()
        suffix=k.split('nut_')[1]
        def hex(w,h,z):return mount.hexagon(w,h).translate((x,y,z))
        def tube(d,z,Z):return cz(d/2,z,Z,x,y)
        pre=tube(8.5,987.7,991.25).cut(hex(5.85,4.5,987.5))
        formed=tube(8.5,987.7,990.95).cut(hex(5.85,3,987.4)).cut(tube(4.6,988,992))
        # Extra material on the preform is a flash allowance, require a shaped punch and gauge.
        web=tube(8.5,987.6,987.7).cut(tube(6.76,987,988))
        host={a:overlap(web,p[a])*10 for a in scene.candidates(web)}
        host={a:t for a,t in host.items()if t>.0001}
        base=max(host,key=host.get)
        root=mods.get(base,p[base])
        mod=root.fuse(formed).clean()
        if len(mod.Solids())==1 and mod.isValid():mods[base]=one(mod)
        blocked=scene.check(tube(4*2,990.11,1330),{k,'H12_M3_'+suffix})
        prehits=scene.check(pre)
        close=scene.check(formed)
        # Detached part, tool reaches down from above, then evaluate horizontal entry and a vertical setting stroke.
        radial=np.array([x,y,0.])/hypot(x,y)
        # Enclose 9 mm punch, nut carrier and handoff over 12 mm at Z991.25.
        nearest=p[base]
        vertical=tube(9,991.26,1008)
        slide=cq.Solid.makeCylinder(5,70,(x,y,1001),tuple(-radial))
        small=overlap(nearest,vertical)+overlap(nearest,slide)
        out.append(dict(id=k,host=base,witness=round(host[base],4),pre_hits=' '.join(prehits),final_hits=' '.join(close),
                       extended=' '.join(blocked),detached_mm3=round(small,4),valid=int(mod.isValid()and len(mod.Solids())==1),
                       pre_mm3=round(pre.Volume(),4),formed_mm3=round(formed.Volume(),4)))
        print(k,base,'pre',prehits,'close',close,'tool',round(small,3),'fused',len(mod.Solids()))
    emit(DOUT/'inserts.csv',out)
    mount.pack({k:(q,'upper','PETG')for k,q in mods.items()},DOUT/'seats.zip')
    emit(DOUT/'seats.csv',[dict(id=k,g_delta=round((q.Volume()-p[k].Volume())*.00127,6),bounds=' '.join(f'{v:.6f}'for v in bb(q)))for k,q in mods.items()])
if __name__=='__main__':trial()
