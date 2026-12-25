"""Screen reported inter-group pairs against full joint sweeps or distance bounds."""
from model import *


def turn(p0,r,y0,y1):
    return cq.Solid.makeCylinder(r,y1-y0,(p0[0],y0,p0[1]),(0,1,0))


def radial(parts):
    sectors={}
    for n,p,r0,r1,y0,y1,y2 in [
            ("S",S,30,32,-324.5,-300.5,-295.5),
            ("E",E,25,27,-328,-307,-302),
            ("W",W,20,20.625,-315,-299.9,-295.5)]:
        q=turn(p,r0,y0,y1).fuse(turn(p,r1,y1,y2))
        sectors[n]=q
        # Verify containment of moving surrogate and every output screw.
        for k,b in parts.items():
            if k.startswith(f"G28_{n}_out") or k==f"G28_{n}_gauge_moving":
                v=sum(abs(t.Volume())for t in b.cut(q).Solids())
                assert v<1.e-4, (k,v)
    return sectors


def verify(parts,pairs,vecs):
    sectors=radial(parts)
    rows=[]
    delta=np.array(vecs)
    known={}
    for a,b in sorted(pairs):
        if any(k.endswith("_moving") or "_out0" in k or "_out1" in k for k in (a,b)):
            rotor,other=sorted((a,b),key=lambda k:0 if k.endswith("_moving") or "_out0" in k or "_out1" in k else 1)
            n=rotor[4]
            q=sectors[n]
            test=parts[other]
            if (n,other) not in known:
                vol=collision(q,test)
                assert vol<1.e-4, (a,b,vol)
                known[n,other]=q.distance(test)
            gap=known[n,other]
            mode="full sector "+n
            count=1
            lower=gap
        else:
            if a=="G28_U_channel":
                pivot=E
                angles=delta[:,1]-delta[:,0]-125
                mode="elbow interval"
            else:
                assert a in ("G28_F_yoke","G28_W_gauge") and group(b)=="hand",(a,b)
                pivot=W
                angles=delta[:,2]-delta[:,1]+86
                mode="wrist interval"
            lo,hi=min(angles),max(angles)
            bb=extent(parts[b])
            radial_bound=max(hypot(x-pivot[0],z-pivot[1]) for x in bb[::3] for z in bb[2::3])
            ang,lower,gap,count=lo,1.e4,1.e4,0
            while ang<=hi:
                d=around(parts[b],pivot,ang,pivot).distance(parts[a])
                assert d>.001 and count<1000,(a,b,d,ang)
                step=.8*d/radial_bound
                lower=min(lower,d-step*radial_bound)
                gap=min(gap,d)
                count+=1
                ang+=degrees(step)
        rows.append(dict(first=a,second=b,method=mode,calls=count,
                         closest_probe_mm=round(gap,5),lower_mm=round(lower,5)))
    return rows,sectors
