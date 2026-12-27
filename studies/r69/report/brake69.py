# SPDX-License-Identifier: MIT
"""Independent G67 longitudinal checks, numerical study only. Run with G67 root."""
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from itertools import product


def read(name):
    path = Path(sys.argv[1]) / "studies/g67/results" / (name + ".csv")
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or any(r["release"] != "0" for r in rows):
        raise ValueError(name)
    return rows


def check(actual, expected, tol=2e-5):
    if not math.isclose(actual, float(expected), abs_tol=tol, rel_tol=0):
        raise ValueError((actual, expected))


G, B, R = 9.80665, 226.7, 75.
masses = {r["case_mass"]: tuple(float(r[k]) for k in ("kg", "x", "y", "z"))
          for r in read("mass") if r["pose"] == "park" and r["head"] == "high"}


# For each side, resolve horizontal and vertical force at the lip.
# Pitch equilibrium then needs the sum of two reachable moment intervals.
def clip(poly, fn):
    out = []
    for p, q in zip(poly, poly[1:]+poly[:1]):
        a, b = fn(*p), fn(*q)
        if a >= 0:
            out.append(p)
        if (a >= 0) != (b >= 0):
            out.append(tuple(x+(y-x)*a/(a-b) for x,y in zip(p,q)))
    return out


def edge(d, h, gap, grade, mu, trailing, mode, signed=False, torque=None):
    m,x,y,z = masses["noRelayCredit"]
    scale = math.hypot(1,grade)
    W = m*G/scale
    duty = grade+.07 if h>0 else -grade-.05*scale
    if mode != "powered":
        duty = -grade if signed and h<0 else grade
    drop = abs(h)
    if gap > math.sqrt(2*R*drop-drop*drop):
        # Half chord projection from the two sill edges to the wheel centre.
        drop = drop/2+R-gap*math.sqrt((R/math.hypot(gap,h))**2-.25)
    c = 1-drop/R
    s = math.copysign(math.sqrt(1-c*c),h)
    front = (d>0) != bool(trailing)
    xe, xf = (176,-198) if front else (-198,176)
    target = W*(d*x-(z-R)*trailing*h/374-z*duty)
    intervals = []
    for side in (1,-1):
        V = W*(1+side*y/B)/2
        H = duty*V
        # (u,v) at the edge leaves (H-u,V-v) on the floor.
        poly = [(-2*W,-W),(2*W,-W),(2*W,2*W),(-2*W,2*W)]
        for lip in (True,False):
            if lip:
                normal = lambda u,v: c*v-s*u
                tangent = lambda u,v: c*u+s*v
            else:
                normal = lambda u,v: V-v
                tangent = lambda u,v: H-u
            poly = clip(poly, lambda u,v: normal(u,v)-5)
            for sign in (-1,1):
                poly = clip(poly, lambda u,v: mu*normal(u,v)/1.5-sign*tangent(u,v))
            if h>0 and mode=="powered":
                poly = clip(poly,tangent)
            if mode=="weak" and side<0 and lip==front:
                for sign in (-1,1):
                    poly = clip(poly, lambda u,v: 1e-8-sign*tangent(u,v))
        intervals.append((poly, V, H))
    def enough(t):
        lo = hi = 0.
        for poly,V,H in intervals:
            bound = t*1000/(1.5*R)
            for sign in (-1,1):
                poly = clip(poly, lambda u,v: bound-sign*(c*u+s*v))
                poly = clip(poly, lambda u,v: bound-sign*(H-u))
            if not poly:
                return False
            moments = [(d*xe+R*s)*v-max(h,0)*u+d*xf*(V-v)-trailing*h*(H-u) for u,v in poly]
            lo += min(moments)
            hi += max(moments)
        return lo-1e-6 <= target <= hi+1e-6
    if torque is not None:
        return enough(torque)
    lo,hi = 0,500
    if not enough(hi):
        return None
    for _ in range(32):
        mid = (lo+hi)/2
        if enough(mid):
            hi = mid
        else:
            lo = mid
    return hi


bounds = {"powered":24, "spring":5.5, "weak":5.5}
trials = read("transition")
check(len(trials),192)
for r in trials:
    mode = {"travel":"powered","hold":"spring","RF_free_hold":"weak"}[r["mode"]]
    t = edge(int(r["d"]),float(r["h"]),31.75,float(r["grade"]),float(r["mu"]),int(r["trailing"]),mode)
    if t is None:
        if r["Tmin"]:
            raise ValueError(r)
    else:
        check(t,r["Tmin"])

surfaces = read("surfaces")
check(len(surfaces),112)
for signed in (False,True):
    counts = Counter()
    for r in surfaces:
        h = int(r["edge"])*max(1e-7,abs(float(r["rise"])))
        ok = True
        for mode,limit in bounds.items():
            both = all(edge(int(r["travel_dir"]),h,float(r["gap"]),float(r["grade"]),
                            float(r["mu"]),axle,mode,signed,limit) for axle in (0,1))
            if not signed:
                check(int(both),r[mode+"_bound"])
            ok &= both
        counts[r["profile"]] += int(ok)
    print("signed downhill hold" if signed else "source grade convention", dict(counts))
# Rectangular 180 N/mm springs. Eliminate heave, pitch and roll analytically.
g_slope = math.hypot(1,.02)
def reactions(W,x,y,z,load):
    a,k = 187,180
    cx = k*a*a/(4*k*a*a-W*z)
    cy = k*B*B/(4*k*B*B-W*z)
    signs = [(1,1),(1,-1),(-1,1),(-1,-1)]
    n = [W/4 + i*cx*(W*(x+11)+z*load)/a + j*cy*W*y/B for i,j in signs]
    if min(n) < 0:
        # Open the unloaded contact just far enough for zero spring force.
        p,q = signs[n.index(min(n))]
        bias = min(n)/(.75-cx-cy)
        n = [0. if (i,j)==(p,q)
             else v+bias*(.25+i*p*cx+j*q*cy) for (i,j),v in zip(signs,n)]
    return n


# No fault labels needed for this screen. Solve for surviving brake force
# with one inactive station or with that tire dragging at full friction.
for decel, grip in product((.02,.05),(.6,.2)):
    n_open = n_hot = n_nom = n_jam = 0
    for state,d,err,j in product(("trial","noRelayCredit","growth"),(-1,1),(0,24),range(4)):
        m,x,y,z = masses[state]
        W = m*G/g_slope
        force = .02*W + m*G*decel
        n = reactions(W,x+err,y-err,z,d*force)
        mu = [.6,grip]*2
        for jam in (False,True):
            needed = []
            for side,sign in enumerate((1,-1)):
                demand = .5*force*(1+sign*(y-err)/B)
                if jam and j%2==side:
                    demand -= mu[j]*n[j]
                caps = [mu[i]*n[i]/1.5 for i in (side,side+2) if i!=j]
                if not 0<=demand<=sum(caps):
                    break
                needed.append(max(demand/len(caps), demand-sum(caps)+max(caps)))
            else:
                if jam:
                    n_jam += 1
                else:
                    n_open += 1
                    n_nom += int(max(needed)*.075*1.5<=5.5)
                    n_hot += int(max(needed)*.075*1.5<=3.85)
    print("deceleration, right grip, feasible of 48 open / nominal / hot / jam",decel,grip,n_open,n_nom,n_hot,n_jam)


def engage(row):
    m,x,y,z = masses[row["mass"]]
    W = m*G/g_slope
    d = int(row["d"])
    x += float(row["bias"])
    y -= float(row["bias"])
    kind = row["condition"]
    cap = [float(row[t])/.075 for t in ("left","right")]*2
    if kind == "openRF":
        cap[1] = 0
    if kind == "jamRF":
        cap[1] = math.inf
    if kind in ("right_off","lag_right"):
        cap[1] = cap[3] = 0
    mu = [.6, .2 if row["surface"]=="split" else .6]*2
    # Find total force consistent with saturated traction and load transfer.
    low,high = 0,W
    for _ in range(45):
        F = (low+high)/2
        n = reactions(W,x,y,z,F*d)
        forces = [min(a,b*c) for a,b,c in zip(cap,mu,n)]
        if min(n)<-1e-8 or sum(forces)<F:
            high = F
        else:
            low = F
    if abs(sum(forces)-F)>1e-5 or min(n)<-1e-5:
        return None
    ax = (F-.02*W)/m
    check(ax/G,row["ax_g"])
    moment = d*sum(v*(s*B-y) for s,v in zip([1,-1]*2,forces))/1000
    check(moment,row["yaw_Nm"])
    return abs(moment)


yaw = defaultdict(list)
app = read("application")
check(len(app),576)
for r in app:
    moment = engage(r)
    check(int(moment is not None),r["converged"])
    if moment is not None:
        yaw[r["condition"]].append(moment)
for name,values in yaw.items():
    print(name, len(values), "absolute yaw moment Nm", round(min(values),3), round(max(values),3))
groups = defaultdict(dict)
for r in read("pulse"):
    n = int(r["n"])
    check(n*60.6+(4-n)*6.7,r["coil_dc_W"])
    check(float(r["ceiling180"])-1.05*float(r["one_time"]),r["release_margin"])
    groups[tuple(r[j] for j in ("profile","supply","logic","temp"))][n] = r
for key,group in groups.items():
    check(float(group[4]["one_time"])-float(group[2]["one_time"]),2*(60.6-6.7)/.89)
    if key[:3] == ("duty","trial","24.0"):
        print("coil pickup headroom W, 4 vs 2 together",key[3],group[4]["release_margin"],group[2]["release_margin"])

