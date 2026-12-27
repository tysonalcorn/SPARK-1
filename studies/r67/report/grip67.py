# SPDX-License-Identifier: MIT
"""G65 flat-floor fault screens. Pass the G65 results directory (corner, mass, compliance CSVs)."""
import csv
from itertools import product
from math import hypot, radians
from pathlib import Path
from sys import argv


def rows(name):
    with (Path(argv[1]) / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(condition):
    if not condition:
        raise ValueError("G65 revision or contact model mismatch")


parts = {r['id']: tuple(map(float, r['bounds'].split())) for r in rows('corner')}
main, spare, metal = (parts[k] for k in ('RF_tire','T_RF_wheel','T_RF_cheek1'))
xf, track = (main[0]+main[3])/2, -(main[1]+main[4])/2
xt, inner = (spare[0]+spare[3])/2, -(spare[1]+spare[4])/2
check((xf, track, xt, inner, spare[2], metal[2]) == (176,217.5,65,207,4,5.5))
# G65 build.py outer cheek is solid at its lower corners. Negative residual
# invalidates the wheel-only contact state, not a physical penetration prediction.
def reserve(drop, pitch, roll):
    return min(metal[2]-drop-(x-xf)*pitch-(y+track)*roll
               for x,y in product(metal[::3],metal[1::3]))


masses = {r['cfg']: tuple(float(r[k]) for k in ('kg','x','y','z'))
          for r in rows('mass') if r['pose']=='park' and r['case']=='T4'}
witness = {}
for r in rows('compliance'):
    if (float(r['K']), float(r['gap']), int(r['detached'])) == (180,4,1):
        witness[r['cfg'], int(r['bias'])] = (
            reserve(float(r['descend_RF']),radians(float(r['pitch_deg'])),radians(float(r['roll_deg']))),
            float(r['extra_N']))
check(len(witness) == 6)
# LF RF LB RB then the four backup wheels. Rear x stations from G65 build.py.
points = [(x,y) for x in (xf,-198) for y in (track,-track)]
points += [(x,y) for x in (xt,-87) for y in (inner,-inner)]


def support(weight, x, y, z, detached):
    # Eliminate heave first. Primary wheels 180 N/mm, backups twice that.
    # Include the first-order central mass shift from a pitched/rolled chassis.
    for keep_lb in (True, False):
        active = [0,3] + ([5] if detached else [1]) + ([2] if keep_lb else [])
        k = [180*(1+(i>=4)) if i in active else 0 for i in range(8)]
        def total(fn):
            return sum(c*fn(a,b,4 if i>=4 else 0) for i,((a,b),c) in enumerate(zip(points,k)))
        cx = total(lambda a,b,h:a)/sum(k)
        cy = total(lambda a,b,h:b)/sum(k)
        xx = total(lambda a,b,h:(a-cx)**2)-weight*z
        yy = total(lambda a,b,h:(b-cy)**2)-weight*z
        xy = total(lambda a,b,h:(a-cx)*(b-cy))
        mx = weight*(x-cx)+total(lambda a,b,h:h*(a-cx))
        my = weight*(y-cy)+total(lambda a,b,h:h*(b-cy))
        det = xx*yy-xy*xy
        if xx <= 0 or det <= 0:
            continue
        pitch, roll = (yy*mx-xy*my)/det, (xx*my-xy*mx)/det
        sink = (weight + total(lambda a,b,h:h))/sum(k)
        def drop(a,b):
            return sink+(a-cx)*pitch+(b-cy)*roll
        errors = [drop(a,b)-(4 if i>=4 else 0) for i,(a,b) in enumerate(points)]
        if all((i in active)==(e>0) for i,e in enumerate(errors) if not (detached and i==1)):
            normal = [c*e for c,e in zip(k,errors)]
            check(abs(sum(normal)-weight)<1e-5)
            return normal, reserve(drop(xf,-track),pitch,roll)
    raise ValueError("Expand active-set search for this variant")


def braking(n, y, force, mu, mode):
    # Let t be tangential backup braking. Yaw fixes primary left and rear-right
    # demands as left-alpha*t and right-(1-alpha)*t, respectively.
    alpha = (track-inner)/(2*track)
    right = force*(track-y)/(2*track)
    left = force-right
    left_cap = sum(min(.6*n[i], 5/.075) for i in [0,2])/1.5
    rear_cap = min(mu*n[3], 5/.075)/1.5
    lo, hi = 0, min(n[5]*mu, 1.9/.0375)/1.5
    if mode == 'open':
        hi = 0
    if mode == 'locked':
        lo = hi = 1.5*hi  # frozen drag comparator, only while moving
    return max(lo,(left-left_cap)/alpha,(right-rear_cap)/(1-alpha)) <= min(
        hi, left/alpha, right/(1-alpha)) + 1e-8


records = []
min_t, max_t = 0, float("inf")
for cfg,bias,direction,decel in product(('guard','hot','vault'),(0,24),(-1,1),(0,.02,.05)):
    m,x,y,z = masses[cfg]
    w = m*9.80665/hypot(1,.02)
    d = .02 + decel*hypot(1,.02)
    x, y = x+bias+direction*d*z, y-bias
    n, gap = support(w,x,y,z,True)
    retained, _ = support(w,x,y,z,False)
    check(sum(retained[4:]) == 0)
    if direction==1 and decel==.05:
        clearance, load = witness[cfg,bias]
        check(abs(gap-clearance)<.0001 and abs(n[5]-load)<.001)
    if cfg=='vault' and bias==0 and direction==1 and decel==.05:
        # LB unloaded. Even placing all right braking at the innermost patch
        # cannot reduce the lone left wheel demand below this limit.
        check(n[2]==0)
        min_left = w*d*(inner+y)/(inner+track)
        left_torque = min_left*.075*1.5
        check(left_torque > 5)
    for mu in (.2,.6):
        # Necessary range for a hypothetical common fixed tangential contribution.
        # No reserve applied to fixed drag. Other braked wheels keep their 1.5 factor.
        rear_cap = min(mu*n[3],5/.075)/1.5
        if decel:
            first = w*d*(track-y)/(track+inner)
            min_t = max(min_t,(first-rear_cap*2*track/(track+inner))*.0375)
            max_t = min(max_t,first*.0375)
        records.append((decel,gap,braking(n,y,w*d,mu,'free'),braking(n,y,w*d,mu,'open'),
                        braking(n,y,w*d,mu,'locked'),braking(retained,y,w*d,mu,'free')))

gaps, loads = zip(*witness.values())
print(f"T4 RF wheel absent, forward 0.05 g | 6 poses, modeled backup {min(loads):.1f}..{max(loads):.1f} N,"
      f" cheek clearance {min(gaps):.3f}..{max(gaps):.3f} mm")
for accel in (0,.02,.05):
    cases = [row for row in records if row[0]==accel]
    check(len(cases)==24)
    counts = (sum(r[2] for r in cases),sum(r[2] and r[1]>0 for r in cases),
              sum(r[3] for r in cases),sum(r[5] for r in cases))
    check(counts == ((22,6,0,0) if accel==.05 else (24,8,24,24)))
    print(f"{accel:.2f} g, 24 rows | RF wheel absent: controlled {sum(r[2] for r in cases)},"
          f" also clear of outer cheek {sum(r[2] and r[1]>0 for r in cases)},"
          f" backup brake open {sum(r[3] for r in cases)}"
          + (f", backup drag fixed {sum(r[4] for r in cases)}" if accel else "")
          + f" | RF tire retained, RF brake open {sum(r[5] for r in cases)}")
print(f"Vault forward 0.05 g unbiased | sole left requires >= {left_torque:.3f} Nm vs 5 Nm")
print(f"Moving screens, right brakes alone | common fixed backup would need"
      f" {min_t:.4f}..{max_t:.4f} Nm before left limit and ground clearance")
print("Digital force and necessary clearance screens only. No stopping or service qualification.")
