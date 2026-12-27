# SPDX-License-Identifier: MIT
"""Independent G61 conditional support and brake bounds. Pass the results folder."""
from csv import DictReader
from math import hypot, sqrt
from pathlib import Path
from sys import argv

def rows(name):
    with (Path(argv[1]) / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(DictReader(f))

case, = [a for a in rows("mass") if a["case"] == "catch" and a["pose"] == "reach"]
m, x, y, z = (float(case[k]) for k in ("kg", "X", "Y", "Z"))
# G61 structure.py, loads.py and stock.py, mm, N. +X forward, +Y left.
g = 9.80665
mid, b, t, yt, radius, helper = -11., 187., 229., 224.626, 75., 32.5
diag = hypot(b,t)
xmin, xmax = mid - b + radius + helper, mid + b - radius - helper

def geometry(X, gap, sign, bias):
    # After one right corner is lost, tilt about the two diagonal contacts.
    # Projection normal to that diagonal is u. The other axis runs along it.
    ux, uy = sign*t/diag, -b/diag
    def project(dx, dy):
        return ((dx-mid)*ux + dy*uy, ux*dy - uy*(dx-mid))
    a, along = project(X, -yt)
    u, v = project(x+sign*bias, y-bias)
    reach = hypot(a, gap)
    return reach, along, (a*u+gap*z)/reach, v, (a*z-gap*u)/reach, ux, uy

def reactions(D, L, U, V, W):
    # For the catch and two diagonal stations, moments set all three normals.
    C = W*U/D
    delta = (W*V - C*L)/diag
    return C, (W-C+delta)/2, (W-C-delta)/2

def remaining(X, gap, sign, acc=.07, contact=22.2):
    D,L,U,V,H,_,_ = geometry(X,gap,sign,24.)
    return min(reactions(D,L,U+H*acc+1016*contact/(m*g),V,m*g)[1:])

def zero(func, lo, hi):
    side = func(lo) > 0
    assert side != (func(hi) > 0)
    for _ in range(48):
        p = (lo+hi)/2
        if (func(p) > 0) == side:
            lo = p
        else:
            hi = p
    return (lo+hi)/2

def interval(gap):
    return [zero(lambda X: remaining(X,gap,sign), xmin,xmax) for sign in (1,-1)]

print(f"G61 catch / reach {m:.3f} kg, conditional rigid support model")
print("Gap mm | right-front lower X, right-back upper X mm | permitted grid stations")
for row in rows("paired_limit"):
    if row["event"] != "combined":
        continue
    gap = float(row["gap"])
    start,end = interval(gap)
    n = sum(start <= xmin + j*.25 <= end for j in range(637))
    assert n == int(row["sample_count"])
    print(f"{gap:5.2f} | {start:8.4f} {end:8.4f} | {n}")
critical = zero(lambda e: interval(e)[1]-interval(e)[0],0,2)
print(f"Vanishing interval {critical:.5f} mm at X {interval(critical)[0]:.4f} mm")
print("Installed X=10, gap 2, RF loss, smaller diagonal reaction N (stop, combined):",
      *(f"{remaining(10,2,1,contact=q):.2f}" for q in (0,22.2)))

# Place outer axles on opposite flats with helper already over upper flat.
# Fore-aft reversal puts the longer lever on the high-axle side.
for h in (6.35,12.70):
    sine = h/(2*b)
    cosine = sqrt(1-sine*sine)
    def min_gap(X):
        return ((b+abs(X-mid))*sine-(radius-helper)*(1-cosine))/cosine
    # No simultaneous square-edge contact needed for this witness.
    assert (radius+helper)*cosine - (radius-helper)*sine > max(31.75,radius)+1
    worst = min(float(r["min_mm"]) for r in rows("sill")
                if abs(float(r["lip"]))==h and float(r["clear"])==2)
    assert -.02 < worst-(2-min_gap(10))*cosine < .001
    print(f"Step {h:.2f}, best rigid gap >= {min_gap(mid):.3f}, X10 >= {min_gap(10):.3f}, worst sampled X10 clearance {worst:.3f} mm")

print("Straight 2% downhill, RF physically absent, X10 passive roller, 2 mm gap")
print("a m/s2 | push N | right rear N | required Nm | required grip | right-loss yaw Nm | split-mu assist Nm")
D,L,U,V,H,ux,uy = geometry(10,2,1,0)
W = m*g/hypot(1,.02)
cy = U*uy + V*ux
for a in (0,.30,.49033):
    for push in (0,22.2):
        force = .02*W + m*a
        shift = (force*H + push*1016)/W
        C,LF,RB = reactions(D,L,U+ux*shift,V-uy*shift,W)
        assert min(C,LF,RB)>0
        right = ((t-cy)*force+(t+263)*push)/(2*t)
        # If right grip is only 0.20, preserve both total force and its yaw moment.
        extra = max(0., right-.20*RB/1.5) * (2*t)/(t+yt)
        print(f"{a:.5f} | {push:4.1f} | {RB:7.2f} | {1.5*right*.075:5.3f} | {1.5*right/RB:5.3f} | {2*t*right/1000:.3f} | {extra*1.5*.0325:.3f}")

# Separate challenge: one unbraked replacement contact at exactly the original wheel line.
d=.02+.05*hypot(1,.02)
ok=rows('balance')
for q in rows('mass'):
    if q['pose']!='reach':continue
    m,x,y,z=(float(q[i])for i in ('kg','X','Y','Z'))
    normal=m*g/hypot(1,.02)
    side=normal*(229-y+24)/458
    rear=normal*(176-x-24-z*d)/374
    lo=max(0,side-rear)
    hi=min(normal-rear,side*(1-1.5*d/.2))
    r=next(r for r in ok if r['case']==q['case'] and r['offset']=='24')
    assert abs(lo-float(r['unbraked_min']))<.01 and abs(hi-float(r['unbraked_max']))<.01
    print('Right-front unbraked at wheel line',q['case'],'min/max N and required rear mu',round(lo,2),round(hi,2),round(1.5*side*d/rear,4))
for lost in ('ok','RF'):
    a=[i for i in rows('lip') if i['lost']==lost]
    print('RF torque',lost,'feasible force rows, also nonnegative helper clearance, total',sum(int(i['feasible']) for i in a),sum(int(i['feasible'])for i in a if float(i['min_roller'])>=0),len(a))

