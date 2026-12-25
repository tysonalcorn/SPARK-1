"""Plain PRT-04-60 alternative, conditional bolt pattern only. No rating transfer."""
from stay import *

def ring(ro,ri,z,Z):
    return cz(ro,z,Z).cut(cz(ri,z-.1,Z+.1))

def points(r,deg):
    return [(r*cos(radians(i+deg)),r*sin(radians(i+deg)))for i in range(0,360,45)]

def down(x,y,z,l):
    return mount.screw(4,l,(0,0,0),0).rotate((0,0,0),(1,0,0),180).translate((x,y,z))

def yaw(p):
    drop={k for k in p if k.startswith(('L_6808_','B2_6808_clip_','B2_flange_'))}
    drop|={'L_spindle','L_cup','B2_locknut','L_base'}
    base=p['L_base']
    new={}
    def install(k,q,metal):
        new[k]=(one(q.clean()),metal,'')
    seat=ring(60,50.8,883,889)
    out=ring(60,50.2,889,895)
    rotor=ring(50,30,884,900)
    hub=ring(41.5,16,900,911)
    for i,(x,y)in enumerate(points(55,22.5)):
        base=base.cut(cz(2,874,884,x,y))
        out=out.cut(cz(2.25,888,896,x,y))
        seat=seat.cut(cz(2.25,882,890,x,y))
        install('P12_outer_'+str(i),down(x,y,895,18),'steel')
    for i,(x,y)in enumerate(points(35,0)):
        rotor=rotor.cut(cz(2,883,901,x,y))
        hub=hub.cut(cz(2.3,899,912,x,y)).cut(cz(4.2,906.5,912,x,y))
        install('P12_inner_'+str(i),down(x,y,906.5,16),'steel')
    for a in range(30,360,60):
        x,y=21*cos(radians(a)),21*sin(radians(a))
        hub=hub.cut(cz(1.8,899,912,x,y)).cut(cz(3.25,899,908,x,y))
    for name,q,typ in [('flange',out,'vendor'),('turn',rotor,'vendor'),('base',base,'6061'),('seat',seat,'6061'),('boss',hub,'6061')]:
        install('P12_'+name,q,typ)
    return drop,new

def main():
    original,weights=load_head()
    p,_=parked(original)
    drop,new=yaw(p)
    reg=[]
    for name,(q,m,_)in new.items():
        reg.append(dict(id=name,material=m,volume=round(q.Volume(),6),bounds=' '.join(f'{a:.5f}'for a in bb(q)),
                        g=round(q.Volume()*dict(steel=7.85,vendor=0,**{'6061':2.7})[m]/1000,5) if m!='vendor' else ''))
    emit(OUT/'yaw.csv',reg)
    emit(OUT/'yaw_out.csv',[dict(id=k,g=weights[k])for k in sorted(drop)])
    print('ring nominal old',sum(weights[k]for k in drop),'new',sum(r['g'] or 0 for r in reg)+254.62)
    mount.pack(new,OUT/'yaw.zip')
    retained={k:q for k,q in p.items()if k not in drop}
    part={k:u[0]for k,u in new.items()}
    scene=Scene(retained|part)
    rows2=[]
    for k,q in part.items():
        hits=scene.check(q,{k})
        if hits:print(k,hits)
        rows2.append(dict(id=k,hits=len(hits),others=' '.join(sorted(hits)),mm3=round(sum(hits.values()),5)))
    emit(OUT/'yaw_fit.csv',rows2)

    static={k:q for k,q in retained.items() if not k.startswith(('B2_stack','L_120T','L_HTD'))}
    st=Scene(static|{k:q for k,q in part.items()if k.startswith(('P12_outer','P12_base','P12_seat','P12_flange'))})
    limits=[]
    for label,q in [('core',ring(50,30,884,900)),('adapter',ring(41.5,16,900,911)),
                    ('heads',ring(24,18,905,911)),('hot_core',ring(50.35,29.65,883.65,900.35)),
                    ('hot_adapter',ring(41.85,15.65,899.65,911.35))]:
        hits=st.check(q)
        d,k=min((q.distance(st.p[name]),name)for name in st.candidates(q,4))
        print(label,'hits',hits,'minimum',round(d,4),k)
        limits.append(dict(zone=label,hits=len(hits),other=' '.join(sorted(hits)),mm3=round(sum(hits.values()),5),distance=round(d,4),nearest=k))
    emit(OUT/'rotation.csv',limits)
    holes=[]
    for a in range(0,45,3):
        for i,(x,y)in enumerate(points(55,a+1.5)):
            g=ring(4.5,2.02,875.1,882.9).translate((x,y,0))
            holes.append(dict(angle=a+1.5,pos=i,x=round(x,4),y=round(y,4),fraction=round(overlap(g,p['L_base'])/g.Volume(),6)))
    emit(OUT/'root.csv',holes)
    print('full angles',[a+1.5 for a in range(0,45,3)if min(h['fraction']for h in holes if h['angle']==a+1.5)>.999])
if __name__=='__main__':main()
