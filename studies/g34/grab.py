"""One ordinary mock lever and fixed fingers. No assumption of a positive hook."""
from model import *
from manual import hardware
from motion import solve, pivot

def run(p,out):
    # Local test for fixing the handle inside the existing 56 mm open gap.
    # Bearing face on upper finger at offset 28 from hand axis. Put the
    # centre of the lever at finger radius 115, level with the flat land.
    handle=hardware((680,472),0)
    rows=[]
    fingers=["H27_finger-1","H27_finger1"]
    ids=["G23_palm","G23_bridge","G28_P_output",*fingers]
    v=solve(631+21,1027+4)
    w=pivot(v)[2]
    assert abs(w[0]-516)<.0001 and abs(w[1]-999)<.0001
    hands={}
    for dx in (0,-1,-5,-10,-20,-35,-45,-60,-85):
        hand={k:around(p[k],W,76,w+np.array([dx,0]))for k in ids}
        # Rectangular lever body and return form the sole contact targets.
        for n,q in hand.items():
            for tag,h in handle.items():
                vol=collision(q,h)
                assert vol<.0001,(n,tag,dx,vol)
                gap=q.distance(h)
                rows.append(dict(dx=dx,part=n,other=tag,distance=round(gap,6),
                                 volume_mm3=round(vol,6)))
        if dx==0:
            hands["land"]=hand|handle
            top=hand["H27_finger1"]
            v0=collision(top.translate((0,0,-.05)),handle["lever"])
            assert v0>.05
            print("Lever land volume under imposed 0.05 mm",v0,flush=True)
        if dx==-85:
            assert hand["H27_finger1"].distance(handle["lever"])>50
            hands["withdrawn"]=hand|handle
    # Continuous interference bound in retreat. Every non-finger part
    # stays behind the bar. Both fingers avoid the return along Y.
    for k in ids:
        b=extent(hands["land"][k])
        if k in fingers:
            assert b[1]>472-810 and b[3]<680
            assert b[2]>1027-1.e-5 or b[5]<1005
        else:
            assert b[3]<620
    save(out/"lever.csv",rows)
    return hands
