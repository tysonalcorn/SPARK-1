"""Stationary door-operator plate and single elevator-button model."""
from model import *
from motion import solve,path,G as groups,pivot,rects,near,boxes,moving,home
from split import split
from gate import verify

def controls(parts,out):
    extra,rows=split(parts)
    save(out/"split.csv",rows)
    p=parts|extra
    specs=rects(p)
    vecs,checks,press,pairs=[],[],[],set()
    views={"joints":extra}
    for z in (1067.,1219.2,1371.6):
        direct=0
        for t in np.linspace(0,1,51):
            v=home+(solve(405,z)-home)*t
            for k in ("H27_finger1","H27_finger-1"):
                q=around(parts[k],W,v[2]+76,pivot(v)[2])
                direct=max(direct,extent(q)[3])
        mocks=["button"]+(["plate"] if z==1067 else [])
        for j,(stage,v) in enumerate(path(z)):
            vecs.append(v)
            hit=set(near(specs,v))
            pairs.update(hit)
            c,r,U,g,B=boxes(specs,v)
            xmax=c[:,0]+np.sum(r*np.abs(U[g,:,0]),axis=1)
            zmin=c[:,1]-np.sum(r*np.abs(U[g,:,1]),axis=1)
            moving_x=max(xmax[g!=3])
            assert min(zmin[g!=3])>550 and min(B[g!=3,1])>-347
            assert max(B[g!=3,4])<-220
            seen=(stage in ("extend","press"))
            if not seen:
                assert moving_x<425
            else:
                assert abs(moving_x-(pivot(v)[2][0]+136))<1.e-5
            if stage=="press":
                assert moving_x<=453.00001
            else:
                assert moving_x<=450.00001
            checks.append(dict(z=z,step=j,stage=stage,upper=round(v[0],6),fore=round(v[1],6),
                               hand=round(v[2],6),fore_relative=round(v[1]-v[0],6),
                               wrist_relative=round(v[2]-v[1],6),moving_max_x=round(moving_x,5),
                               wall_gap=round(462-moving_x,5),lowest_z=round(min(zmin[g!=3]),4),
                               direct_max_x=round(direct,5),check_pairs=len(hit)))
        # At the end of a 3 mm press. Local coupon thickness behind the face.
        terminal=moving(p,solve(453,z))
        casing=box((462,-390,z-127),(482,-136,z+127))
        scene=Scene(terminal)
        assert not scene.hits(casing)
        for mode in mocks:
            if mode=="button":
                cap=cq.Solid.makeCylinder(12.5,9,(453,-277.5,z),(1,0,0))
            else:
                cap=box((453,-313,z-82),(462,-213,z+18))
            assert not scene.hits(cap)
            struck=scene.hits(cap.translate((-.05,0,0)))
            assert set(struck)==({"H27_finger1"} if mode=="button" else {"H27_finger-1","H27_finger1"})
            assert abs(sum(struck.values())-(3.6 if mode=="button" else 14.4))<.01
            press.append(dict(mode=mode,z=z,wall_gap=9,land_count=1 if mode=="button" else 4,
                              probe_mm=.05,witness_mm3=round(sum(struck.values()),5),
                              y=-277.5 if mode=="button" else -263.,center_z=z if mode=="button" else z-32))
            if mode=="plate" or z==1371.6:
                scene_parts={k:v for k,v in p.items() if (k.startswith(("G28","R9_")) and group(k)=="fixed")
                             or k in ("TR_pan","T29_yoke","G23_tie")}
                views[mode]=scene_parts|terminal|{"control":cap,"backing":casing}
        print("Control",z,len(path(z)),direct,"mm direct maximum",flush=True)
    save(out/"reach.csv",checks)
    save(out/"contact.csv",press)
    assert len(checks)==296 and len(press)==4 and len(pairs)==188
    # The return is the reversed pose list. No path blending is assumed.
    rows,sectors=verify(p,pairs,vecs)
    save(out/"pairs.csv",rows)
    views["sectors"]=sectors
    print("Distinct swept pairs",len(rows),flush=True)
    return views
