"""Partial, stationary lever-following test with an unlatched horizontal mock bar."""
from model import *
from gate import verify
from motion import near, solve, pivot, rects, boxes, G
from split import split
from manual import hardware


def track(parts,out):
    # Hold Z while tracing an ideal already-released lever. This intentionally
    # omits a latch, positive grip, linkage compliance and any actuation.
    p=parts|split(parts)[0]
    specs=rects(p)
    pairs=set()
    rows=[]
    poses=[]
    for i in range(37):
        a=i/2
        cs,sn=uv(a)
        x=680-(49+735*sn)/cs
        radius=(735+49*sn)/cs
        v=solve(x+21,1031)
        poses.append(v)
        pairs.update(near(specs,v))
        wrist=pivot(v)[2]
        assert abs(wrist[0]+115-x)<1.e-5 and abs(wrist[1]-999)<1.e-6
        c,r,U,g,b=boxes(specs,v)
        xmax=c[:,0]+np.sum(r*np.abs(U[g,:,0]),axis=1)
        zmin=c[:,1]-np.sum(r*np.abs(U[g,:,1]),axis=1)
        moving=g!=3
        assert min(zmin[moving])>550 and max(b[moving,4])<-220
        lower=(680-xmax)*cs-(472-b[:,1])*sn
        assert min(lower[moving])>0
        h=hardware((680,472),-a)
        hand={k:around(p[k],W,76,wrist) for k in ("H27_finger1","H27_finger-1","G23_palm","G23_bridge")}
        gap=min(q.distance(h["lever"])for q in hand.values())
        assert gap<1.e-5
        for n,q in hand.items():
            for label in ("lever","return"):
                assert collision(q,h[label])<.0001,(a,n,label)
        witness=collision(hand["H27_finger1"].translate((0,0,-.05)),h["lever"])
        assert witness>1
        # A nominal normal reaction on the lever, not a grip model.
        rows.append(dict(theta=a,lever_x=round(x,4),contact_radius=round(radius,4),
                         shoulder_deg=round(v[0],4),elbow_relative=round(v[1]-v[0],4),
                         wrist_relative=round(v[2]-v[1],4),
                         leaf_clear_lower_mm=round(min(lower[moving]),4),
                         upper_land_witness_mm3=round(witness,4),
                         yaw_at_22N2_Nm=round(22.2*abs(263*cs-(x+8)*sn)/1000,4),
                         pitch_at_22N2_Nm=round(22.2*cs*.086,4)))
    # The starting wrist is straighter than at the button station. Re-evaluate
    # relative sweeps rather than assuming coverage of new angles or pairs.
    save(out/"partial.csv",rows)
    print("Lever poses",len(rows),len(pairs),min(r["leaf_clear_lower_mm"] for r in rows),flush=True)
    screen,_=verify(p,pairs,poses)
    save(out/"partial_pairs.csv",screen)
