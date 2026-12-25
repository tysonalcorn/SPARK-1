"""Piecewise bounds for a mock powered entrance, carriage and guarded dwell."""
from model import *


def run(out):
    corners=np.array([(x+8,y)for b in bounds.values()for x in b[::3]for y in b[1::3]])
    # Centre of rotation is the projected midpoint of G25 tread axes.
    outer=max(np.linalg.norm(corners,axis=1))
    assert 488.15<outer<488.16
    envelope=hypot(900,100)
    # 900 opening, Y = -450 to 450. Out-of-plane controls stay clear
    # of the opening. Bound the leaf including a 60 offset on both sides.
    y0,y1=-800.,-18.15
    x0,x1,x2=-470.,-1520.,1350.
    span=(corners[:,0].max()-corners[:,0].min())
    right=-min(corners[:,1])
    left=max(corners[:,1])
    # Bound both a swinging powered leaf and a fixed fully open obstacle.
    side=450-envelope-y0-left
    turn=-x1-envelope-outer
    cross=min(y1-right+450,350-y1-left)
    tail=x2+min(corners[:,0])-envelope
    legs=[("press_and_fold",x0,y0,0,side,0.,0.),
          ("back_clear",x1,y0,0,side,x0-x1,0.),
          ("turn_in",x1,y0,90,turn,0.,90.),
          ("lateral_via_forward",x1,y1,90,turn,y1-y0,0.),
          ("turn_out",x1,y1,0,turn,0.,90.),
          ("pass_open",x2,y1,0,cross,x2-x1,0.),
          ("clear_to_close",x2,y1,0,tail,0.,0.)]
    assert abs(span-605)<1.e-4
    assert min(q[4] for q in legs)>50
    rows=[]
    for name,x,y,yaw,gap,travel,deg in legs:
        rows.append(dict(end_state=name,axle_x=x,axle_y=y,heading_deg=yaw,
                         leaf_lower_mm=round(gap,4),travel_mm=travel,turn_deg=deg,
                         disposition="NO RELEASE"))
    save(out/"route.csv",rows)
    # At either swing sign the largest inward Y projection is the one
    # using the 100 mm of total near-edge overhang. Uniformly conservative.
    angles=[]
    for kind in ("swing","elevator"):
        for opening in ((900,) if kind=="swing" else (815,915)):
            for theta in (range(85,91) if kind=="swing" else [90]):
                for psi in (-5,-2,0,2,5):
                    pts=corners@uv(90-psi)
                    yc=y1 if kind=="swing" else 31.85
                    extra=900*cos(radians(theta))+100*sin(radians(theta)) if kind=="swing" else 0
                    a,b=yc+min(pts)+opening/2,opening/2-extra-yc-max(pts)
                    angles.append(dict(gate=kind,opening_mm=opening,degrees=theta,
                                       yaw_error=psi,right_mm=round(a,4),left_mm=round(b,4),
                                       after_50_mm=round(min(a,b)-50,4)))
    save(out/"portal.csv",angles)
    # Assumed test spacing only. Never seek more time by holding the door.
    distance=sum(q[5]for q in legs)
    times=[]
    for v in (40,60,100):
        for rate in (10,20):
            crossing=(2*envelope+span+100)/v
            total=distance/v+180/rate
            times.append(dict(speed_mm_s=v,turn_deg_s=rate,translation_mm=distance,
                              lower_after_stow_s=round(total,4),crossing_reservation_s=round(crossing,4),
                              ideal_reverse_exit_s=round(total,4),
                              straight_lift_gate_min_s=round((span+100)/v,4)))
    save(out/"timing.csv",times)
    # Candidate for independent survey planning. Never consumed as waypoints.
    pull={}
    for k,a in enumerate((0,90)):
        common={"wall_negative":box((0,-1400,0),(100,-450,2100)),
                "wall_positive":box((0,450,0),(100,1400,2100)),
                "leaf":box((0,-450,0),(40,450,2100)).rotate((0,450,0),(0,450,1),-a),
                "paddle":box((-12,-1113,985),(0,-1013,1085))}
        # Coarse plan rectangles enclose every S30 parked solid.
        for j,(x,y) in enumerate(([(x0,y0)] if k==0 else [(0,y1)])):
            common["robot_bound"]=box((x-249,y-right,0),(x+356,y+left,1219.2))
            for key,q in common.items():
                if key!="robot_bound":
                    assert collision(common["robot_bound"],q)<1.e-6
        pull["operator" if not k else "crossing"]=common
    print("Axle radius, leaf radius, distance",outer,envelope,distance,flush=True)
    return pull
