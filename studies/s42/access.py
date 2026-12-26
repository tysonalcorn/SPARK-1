"""Staging and adverse controls. All poses unpowered, no hands or force qualification."""
from model import *
out=[];stats=[];shift=[]
for i,name in [(-1,'back'),(1,'front')]:
    p=readin(D/(name+'.csv'),D/(name+'.zip'))
    gear={k:v for k,v in p.items()if k not in t}
    for j,k in product([-1,1],repeat=2):
        marker=f'{i}_{j}_{k}'
        # Swing inward 10 mm above the caul, lower only when centered.
        for reach in (76.2,80):
            for f in np.arange(0,1.01,.1):
                s=setup(i,j,k,reach,at=-39,angle=f*math.asin(67/reach))
                for n,b in only(s,'pad','reach').items():
                    test(out,'swing unloaded '+str(reach),n+' '+str(round(f,2)),b,base|{u:v for u,v in gear.items() if not (u.endswith(marker)and u.startswith(('pad','reach','upright')))})
            for sep in (4,2,0):
                s=setup(i,j,k,reach,at=-49+sep)
                for n,b in only(s,'pad','reach').items():test(out,'lower unloaded '+str(reach),n+' '+str(sep),b,base|{u:v for u,v in gear.items() if not (u.endswith(marker)and u.startswith(('pad','reach','upright')))})
            # Negative control lifting from above assembled opposed post
            b=setup(i,j,k,reach)['pad'+marker]
            x,y,z,X,Y,Zb=bb(b)
            sw=slab(i*(-49),i*134,y,Y,z,Zb)
            test(out,'vertical shortcut '+str(reach),marker,sw,base)
    for k,v in face(i).items():
        if k.endswith('M3'):
            x,y,z,X,Y,Zb=bb(v)
            j=np.sign(y)
            for dia in [5.6,15,26]:
                test(out,'M3 driver '+str(dia),k,yc(j*168.95,j*300,(x+X)/2,(z+Zb)/2,dia),p)
        if group[k]!='panel':continue
        x,y,z,X,Y,Zb=bb(v)
        j=np.sign(y)
        stem='T9_'+('U0'if z<614 else 'U1')+('_front' if i==1 else '_rear')+('_L_' if j==1 else '_R_')
        a={n:w.translate((0,j*4.25,0))if n.endswith('M3')else w for n,w in only(p,stem).items()}
        a[k]=v
        assert len(a)==5
        rest={n:w for n,w in p.items()if n not in a}
        for dy,dx in [(m,0)for m in (1,2,5,8)]+[(8,m)for m in (2,7,30,70,120,165,200)]:
            path=cq.Compound.makeCompound([b.translate((i*dx,j*dy,0))for b in a.values()])
            test(out,'quarter removal',k+' '+str(dy)+' '+str(dx),path,rest)
        # Proxy 10 mm extra room for hand/fixture near workholding only.
        for err in (0,10,20,35):
            sw=slab(x+min(i*200,0)-err,X+max(i*200,0)+err,y+min(j*8,0)-err,Y+max(j*8,0)+err,z-err,Zb+err)
            test(out,'handling envelope '+str(err),k,sw,gear)
            if err==20:test(out,'centered handling comparator',k,sw,{n:v.translate((0,0,-24)) for n,v in gear.items()})
    opp=face(-i)
    for k,v in opp.items():
        if group[k]=='panel':test(out,'wrong face below',k,v,gear)
    # Free screw drive through each side at slot and a low tool through the opposite cradle
    for k,v in only(base,'spacer_M5').items():
        x,y,z,X,Y,Zb=bb(v)
        if np.sign(x)!=i:continue
        test(out,'upper fastener',k,yc(np.sign(y)*162.26,np.sign(y)*272,(x+X)/2,(z+Zb)/2,9.5),base|gear)
    for tag,u in [('bare',base),('covers',base|face(i))]:
        masses={k:v.Volume()*mat[k]/1.e6 for k,v in u.items()}
        mass=sum(masses.values())
        cg=sum((m*np.array(u[k].Center().toTuple())for k,m in masses.items()),np.zeros(3))/mass
        height=72+i*cg[0]
        # Simple static sensitivity. Avoid credit for friction or clamp. Holes under rail lines need review.
        free=mass*9.80665*min(135-abs(cg[1]),328.5-abs(cg[2]-Z))/(229 if tag=='covers'else 144)
        stats.append(dict(up=name,scope=tag,solids=len(u),kg=round(mass,6),cg_robot=txt(cg),cg_above_table_mm=round(height,3),simple_edge_N=round(free,3),release=0))
    # Nominally offset the rail from a line of through-holes, then challenge registration.
    for off,ang in product([0,2,4,6],(0,.25,.5,1)):
        margin=125-96-10-10-off-352.5*math.sin(math.radians(ang))
        shift.append(dict(up=name,translation=off,angle=ang,margin_to_nearest_hole_mm=round(margin,5),release=0))
save('access',out)
save('balance',stats)
save('registration',shift)
print('balance',stats[:2])
for stage in sorted(set(x['stage']for x in out)):
    rows=[x for x in out if x['stage']==stage]
    print(stage,len(rows),sum(x['hits']>0 for x in rows))

