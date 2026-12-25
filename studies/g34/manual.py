"""Static arm and swept door limits. Digital mock geometry in millimetres."""
from model import *
from motion import solve

def hardware(hinge, deg):
    x,y=hinge
    # Two simplified operating faces. A 120 mm in-plane grip zone runs
    # from radius 710 to 830, with effective contact 60 from the leaf.
    # The bar gauge is deliberately omitted for a lever-side pull.
    start=(x,y,0)
    shapes={"leaf":box((x,y-900,0),(x+40,y,2100)),
            "lever":box((x-60,y-830,1005),(x-38,y-710,1027)),
            "return":box((x-38,y-830,1005),(x,y-810,1027))}
    return {k:q.rotate(start,(x,y,1),deg) for k,q in shapes.items()}


def manual(p,out):
    regular=np.stack(list(bounds.values()))
    g=np.array([group(k)=="fixed" for k in bounds])
    rows=[]
    scene=Scene(p,bounds,set(p))
    # Compare existing pose with a new approach shifted 230 mm back and
    # 115 mm toward the hinge. Repositioning would precede all arm contact.
    for task,x,y in [("original",450,587),("setback",680,472)]:
        for deg in sorted(set(range(0,36))|{45,60,75,90}):
            sn,cs=sin(radians(deg)),cos(radians(deg))
            d=(x-regular[:,3])*cs-(y-regular[:,1])*sn
            # Signed distance to the infinite near plane is conservative for
            # the finite leaf. Report negative values without inferring a hit.
            low=float(min(d))
            j=int(np.argmin(d))
            a=y+263
            rad=(a+60*sn)/cs if deg<90 else None
            tip=x-(60+a*sn)/cs if deg<90 else None
            ok=deg<90 and 710<=rad<=810
            screen=deg<90 and abs(tip-136-S[0])<620
            ik=""
            if screen:
                try:
                    v=solve(tip,1016)
                    ik=" ".join(f"{a:.3f}" for a in v)
                except ValueError:
                    pass
            # Purely ideal landing. The point must be able to slide freely.
            # The lever does not mechanically capture an open finger.
            rows.append(dict(test=task,degrees=deg,body_lower_mm=round(low,4),
                             fixed_lower_mm=round(min(d[g]),4),limiter=list(bounds)[j],
                             point_x_mm="" if tip is None else round(tip,4),
                             contact_r_mm="" if rad is None else round(rad,4),
                             inside_clear_band=int(ok),ideal_arm_pitch_deg=ik))
    save(out/"manual.csv",rows)
    for deg in (0,7,10,15,18,20):
        row=next(r for r in rows if r["test"]=="setback" and r["degrees"]==deg)
        assert row["body_lower_mm"]>35 and row["ideal_arm_pitch_deg"] and row["inside_clear_band"]
        assert all(not scene.hits(q) for q in hardware((680,472),-deg).values())
    # Continuous parked-body bound to 18 degrees for the near-side handle.
    # Hardware extends 60 mm *toward* the body only above z=1005.
    high=regular[regular[:,5]>=1005]
    def bound(block):
        return min((680-block[:,3])*cos(radians(18))-(472-block[:,1])*sin(radians(18)))
    assert bound(regular)>50 and bound(high)>110
    # Analytic obstruction bounds independent of elbow pitch.
    # The effective contact locus is at fixed shoulder-plane Y.
    push=[]
    for deg in range(0,46):
        sn,cs=uv(deg)[1],uv(deg)[0]
        x=450+(735*sn-60)/cs
        r=(735-60*sn)/cs
        wrist_radius=hypot(x-136-S[0],1016-32-S[1])
        push.append(dict(degrees=deg,point_x_mm=round(x,4),contact_r_mm=round(r,4),
                         pitch_reach_left=round(620-wrist_radius,4),
                         tangential_drift_mm=round(r-735,4)))
    save(out/"bar.csv",push)
    assert push[30]["pitch_reach_left"]<0
    print("Continuous parked pull to 18, leaf and high slice",bound(regular),bound(high),
          "bar first lost",next(r for r in push if r["pitch_reach_left"]<0),flush=True)
    # Two stationary obstruction views. Include the actual tray and both
    # pods at their original project coordinates, with the arm parked.
    body={k:q for k,q in p.items() if k in ("TR_pan","T29_yoke","W9_R_nose_crown","W9_R_nose_door",
                                           "H27_finger-1","H27_finger1","G23_palm","G28_F_yoke",
                                           "V25_prox_shell","V25_dist_shell","G28_U_channel")}
    old=hardware((450,587),-7)
    new=hardware((680,472),-18)
    assert collision(old["leaf"],body["TR_pan"])>1800
    return {"original":body|old,"setback":body|new}
