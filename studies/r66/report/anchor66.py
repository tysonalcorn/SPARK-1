"""G63 independent digital checks. Pass the results directory with mass, fixture and stops CSVs."""
import csv
from itertools import combinations, product
from math import hypot
from pathlib import Path
from sys import argv


def rows(name):
    with (Path(argv[1]) / (name + '.csv')).open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def check(ok):
    if not ok:
        raise ValueError("G63 model or revision mismatch")


# G63 ASSEMBLY / loads.py. Point contacts, mm. Left and right front then rear.
wheel = [(176, 245.5), (176, -245.5), (-198, 245.5), (-198, -245.5)]
feet = [(92, 182), (92, -182), (-96, 182), (-96, -182)]
points = wheel + feet
g = 9.80665
masses = {(r['cost'], r['mode'], r['pose']): tuple(float(r[k]) for k in ('kg','x','y','z'))
          for r in rows('mass')}
tasks = dict(zero=(0,0,0,0,0), tray=(0,0,0,0,0), call=(-5,0,420,-300,1372),
             usb=(-15,0,432,-280,810), pull=(22.2,0,485,-350,1219),
             bar=(-22.2,0,485,-350,1219), lateral=(0,-22.2,485,-350,1219))


def demand(cost, bias, task):
    m, x, y, _ = masses[cost, 'work', 'reach']
    fx, fy, a, b, h = tasks[task]
    tray = .5*g if task == 'tray' else 0
    return (m*g + tray, m*g*(x+bias) + h*fx + 300*tray,
            m*g*(y-bias) + h*fy - 50*tray), (-fx, -fy, b*fx-a*fy)


def edge(a, b, load):
    """Moment in N mm. Orientation chosen positive on the unsupported side."""
    w, mx, my = load
    u, v = b[0]-a[0], b[1]-a[1]
    return (v*(mx-a[0]*w) - u*(my-a[1]*w))/hypot(u, v)


fixture = rows('fixture')
check(len(fixture) == 84)
moments, ties, rail, combined = [], {}, [], []
for r in fixture:
    load, _ = demand(r['case'], float(r['offset']), r['task'])
    xy = float(r['x']), float(r['y'])
    moment = edge(wheel[3], wheel[0], load)
    arm = -edge(wheel[3], wheel[0], (1, *xy))
    tie = moment/arm
    check(abs(moment/1000 - float(r['moment_Nm'])) < 1e-5 and abs(tie-float(r['pull_N'])) < 1e-4)
    moments.append(moment/1000)
    ties[xy] = max(ties.get(xy, 0), tie)
    # RF wheel + RF foot absent. RB foot extends the old three-wheel triangle.
    combined.append(edge(feet[3], wheel[0], load)/1000)
    # Entire right rail loses contact, mass retained. Both vertical ties lie on this edge.
    check(abs(edge(wheel[2], feet[2], (1, *xy))) < 1e-8)
    rail.append(edge(wheel[2], feet[2], load)/1000)
for a, b, remaining in [(feet[3],wheel[0],(0,2,3,4,6,7)), (wheel[2],feet[2],(0,2,4,6))]:
    check(all(edge(a, b, (1, *points[i])) <= 1e-8 for i in remaining))
check(min(rail) > 0 and min(combined) > 0)
print(f"84 fixture rows | max overturn {max(moments):.3f} Nm | rear/outer tie "
      f"{ties[feet[2]]:.2f}/{ties[wheel[2]]:.2f} N at incipient balance")
print(f"RF pair lost, remaining feet credited | edge moment {min(combined):.2f}..{max(combined):.2f} Nm")
print(f"Right rail contact lost | edge moment {min(rail):.2f}..{max(rail):.2f} Nm, tie arms both 0 mm")


def normals(load, missing, rate, height):
    # Solve for plane slopes by centered stiffness-weighted moments. Try active sets.
    k = [0 if i in missing else 180 if i < 4 else rate for i in range(8)]
    dz = [height if i == 5 else 0 for i in range(8)]
    w, mx, my = load
    live = tuple(i for i in range(8) if k[i])
    for count in range(len(live),2,-1):
        for active in combinations(live, count):
            def total(fn):
                return sum(k[i]*fn(i, *points[i]) for i in active)
            stiff = total(lambda i,x,y: 1)
            cx = total(lambda i,x,y: x)/stiff
            cy = total(lambda i,x,y: y)/stiff
            xx = total(lambda i,x,y: (x-cx)**2)
            yy = total(lambda i,x,y: (y-cy)**2)
            xy = total(lambda i,x,y: (x-cx)*(y-cy))
            rx = mx - w*cx - total(lambda i,x,y: dz[i]*(x-cx))
            ry = my - w*cy - total(lambda i,x,y: dz[i]*(y-cy))
            det = xx*yy-xy**2
            if det <= 1e-10*xx*yy + 1e-8:
                continue
            sx, sy = (rx*yy-ry*xy)/det, (ry*xx-rx*xy)/det
            sink = (w-total(lambda i,x,y: dz[i]))/stiff
            force = [k[i]*(sink+sx*(x-cx)+sy*(y-cy)+dz[i]) for i,(x,y) in enumerate(points)]
            if all((v > 0) == (i in active) for i,v in enumerate(force)):
                n = [max(v, 0) for v in force]
                check(abs(sum(n)-w)<1e-5)
                return n
    raise ValueError("Contact iteration failed")


def fits(n, target):
    # Transform the foot friction diamond to independent boxes on Fx+Fy and Fx-Fy.
    # Greedy allocation in order of yaw lever gives exact extrema in each box.
    fx, fy, yaw = target
    span = sum(n[4:])*.2/1.5
    if abs(fx)+abs(fy) > span+1e-6:
        return False
    for sign in (1, -1):
        total = 0
        for j in (1, -1):
            residual = fx+j*fy+span
            arms = sorted(((j*x-y)*sign/2, v*.2/1.5) for (x,y),v in zip(feet,n[4:]))
            for lever, cap in reversed(arms):
                add = min(residual, 2*cap)
                total += lever*(add-cap)
                residual -= add
        if total < sign*yaw-1e-5:
            return False
    return True


for lost in [(), (1,), (5,), (0,1,2,3)]:
    failures = []
    peak = 0
    for cost,bias,task,k,h in product(('bus','limit','vault'), (0,24), tasks, (350,1500), (-1,0,1)):
        load, target = demand(cost,bias,task)
        n = normals(load,lost,k,h)
        peak = max(peak, max(n[4:]))
        if not fits(n, target):
            failures.append((cost,bias,task,k))
    label = {(): 'intact', (1,): 'RF wheel off', (5,): 'RF pad off', (0,1,2,3): 'feet only'}[lost]
    print(f"{label} | {252-len(failures)}/252 stationary, highest pad {peak:.2f} N")
    if lost == (5,):
        check(len(failures) == 6 and set(failures) == {(c,24,'lateral',350) for c in ('bus','limit')})
    else:
        check(not failures)


# Travel without feet. Compare free redistribution and equally stiff wheel springs.
checks = rows('stops')
worst, yaw, mu, available = [], [], [], []
paired = diagonal = 0
for r in checks:
    m,x,y,z = masses[r['cost'], 'travel', r['pose']]
    off = float(r['offset_mm'])
    w = m*g/hypot(1,.02)
    d = .02 + float(r['stop_g'])*hypot(1,.02)
    back = w*(176-x-off-z*d)/374
    right = w*(245.5-y+off)/491
    rb = (back+right)/2 - w/4
    force = d*right
    if r['fault'] == 'Rchain':
        check(r['elastic'] == r['optimistic'] == '0')
        yaw.append(force*.491)
    if r['fault'] == 'RFpatch_RBbrake':
        check(right > back and r['vertical'] == r['elastic'] == r['optimistic'] == '0')
        paired += 1
    if (r['fault'] in ('RFbrake','RFbrake_LBbrake') and float(r['mu_R']) == .2
            and float(r['stop_g']) == .05):
        need = 1.5*force/.2
        check(abs(float(r['RF_N'])-(right-rb)) < 1e-4)
        check((need <= min(right,back)) == bool(int(r['optimistic'])))
        check((need <= rb) == bool(int(r['elastic'])))
        if r['fault'] == 'RFbrake_LBbrake':
            # With RF and LB inactive, only LF brakes left. At maximal RB load,
            # LF also carries its maximum. Check both free and spring witnesses.
            left_min = 1.5*d*(w-right)/.6
            check(min(w-right-back+min(right,back),w-right-back+rb) >= left_min)
            diagonal += 1
            continue
        worst.append(need)
        mu.append(.2*need/rb)
        available.append(min(right,back) >= need)
check(paired == 48 and diagonal == 12)
print("RF contact and RR brake lost | 0/48 vertical. RF + LB brakes lost | free 6/12, springs 0/12 on split grip")
check(len(yaw) == 48 and len(worst) == 12 and min(mu) > .2 and sum(available) == 6)
print(f"RF brake loss | free {sum(available)}/12, springs 0/12, rear-right grip needs"
      f" {min(mu):.3f}..{max(mu):.3f}, load target up to {max(worst):.2f} N at grip 0.20")
print(f"Right brake chain lost | 0/48, yaw {min(yaw):.2f}..{max(yaw):.2f} Nm")
print("Digital comparisons only. No restraint or stop qualification.")
