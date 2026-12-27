# SPDX-License-Identifier: MIT
"""G72 six-tie rail comparison. Pass the G72 results directory. SI forces, mm."""
import csv
from hashlib import sha256
from itertools import product
from math import hypot, isclose, pi, sqrt, tan, radians
from pathlib import Path
import sys


def require(ok, why):
    if not ok:
        raise ValueError(why)


raw = (Path(sys.argv[1]) / 'load_limits.csv').read_bytes()
require(sha256(raw).hexdigest() ==
        '13fe869cbc4436f33cc9f0bbca5c0ee00b04467d2c1ea77bfe40cd43016dfa40', 'G72 table changed')
# G72 SERVICE.md, front plan. Rear exchanges the x signs. Both thrust signs tested.
xy = [(-32, -13), (-32, 13), (32, -13), (32, 13), (-6.5, -13), (6.5, 13)]
layouts = {'four': range(4), 'six': range(6)}
for n in (4, 6):
    for lost in range(n):
        layouts[f'joined{n}_loss{lost}'] = [i for i in range(n) if i != lost]
for prefix in ('half', 'sole'):
    layouts[prefix+'0'], layouts[prefix+'1'] = (0, 1, 4), (2, 3, 5)
# G72 witness.csv, largest peak_N with under=1, rigid +6.35, +8 deg, d=-1.
# Deliberately paired with independent edge and torque extremes. Not a measured cycle.
peak = 831.99779261
loads = [444, 675, peak, 1.5*peak, 1350]
area = pi*(5**2 - 3.35**2)


def forces(indices, F, H, arm):
    # Fit a plane of vertical reactions about the group's centroid.
    n = len(indices)
    cx, cy = (sum(xy[i][k] for i in indices)/n for k in (0, 1))
    centered = [(xy[i][0]-cx, xy[i][1]-cy) for i in indices]
    xx = sum(x*x for x, y in centered)
    yy = sum(y*y for x, y in centered)
    cross = sum(x*y for x, y in centered)
    det = xx*yy - cross**2
    require(det > 0, 'rank loss')
    X, Y = F*cx-120*H, F*(cy-arm)
    a, b = (X*yy-Y*cross)/det, (Y*xx-X*cross)/det
    spin = H*(arm-cy)/(xx+yy)
    r = [(a*x+b*y-F/n, -spin*y-H/n, spin*x) for x, y in centered]
    # Check all components of the reaction wrench about the unshifted origin.
    rz, rx, ry = map(sum, zip(*r))
    mx = sum(xy[i][1]*z for i, (z, u, v) in zip(indices, r))
    my = -sum(xy[i][0]*z for i, (z, u, v) in zip(indices, r))
    mz = sum(xy[i][0]*v-xy[i][1]*u for i, (z, u, v) in zip(indices, r))
    residual = [rz+F, rx+H, ry, mx+arm*F, my-120*H, mz-arm*H]
    require(max(map(abs, residual)) < 1e-6, 'equilibrium')
    return [(i, max(0, 1.5*z), hypot(u, v)) for i, (z, u, v) in zip(indices, r)]


checks = {}
for row in csv.DictReader(raw.decode().splitlines()):
    kind, proof, torque = row['layout'], int(row['proof']), float(row['torque'])
    share = 0.5 if kind.startswith('half') else 1
    span = 52.5 if kind.startswith(('sole', 'half')) else 106
    preload = 0.6*proof
    trials = []
    for force, edge, sign in product(loads, (0, 17.5), (-1, 1)):
        F, H = force*share, sign*share*torque/.075
        reactions = forces(layouts[kind], F, H, edge+67.5)
        ratio = max(hypot(preload+p, sqrt(3)*s)/proof for i, p, s in reactions)
        # G72's 0.01 N denominator floor is a reporting convention only.
        slip = max(s/max(.01, .12*(preload-p)) for i, p, s in reactions)
        root = F*(27+edge)/(span*6.35**2/6)
        trials.append((ratio, slip, root))
    counts = sum(q < 1 and f < 1 for q, f, _ in trials)
    results = [max(v) for v in zip(*trials)] + [preload/area, counts, len(trials), 0]
    for field, value in zip(('worst','worst_slip','worst_root','tube_MPa','passes','count','release'), results):
        require(isclose(float(row[field]), value, abs_tol=2e-8), (kind, field, value, row[field]))
    checks[kind, proof, torque] = results
require(len(checks) == 64, 'layout grid')
print('G72 matched 64 summaries from 1280 load cases, including 800 missing-tie cases.')
for proof in (11600, 19500):
    for torque in (12, 36.1):
        desc = []
        for n in (4, 6):
            tests = [checks[f'joined{n}_loss{i}', proof, torque] for i in range(n)]
            desc.append(f'{n} ties {max(t[0] for t in tests):.4f} proof, {sum(t[4] for t in tests)}/{20*n} inside')
        print(f'{proof} N proof, {torque:g} Nm: ' + ' | '.join(desc))

# Intersect the slip and proof constraints at the SAME remaining fastener.
critical = forces(layouts['joined6_loss1'], 1350, -36.1/.075, 85)
idx, opening, shear = max(critical, key=lambda v: v[1])
floor = opening + shear/.12
print(f'Front loss 1, edge 17.5 mm, 1350 N, -36.1 Nm: tie {idx} opening {opening:.1f} N, shear {shear:.1f} N.')
for proof in (11600, 19500):
    ceiling = sqrt(proof**2-3*shear**2)-opening
    require((floor < ceiling) == (proof == 19500), 'proof/slip overlap')
    # Hypothetical proud spacer and rigid faces. All preload through a uniform
    # steel sleeve, assumed E=200 GPa. Positive gap means no rail clamp credit.
    shortening = 0.6*proof*50.8/(area*200000)
    print(f'{proof} N proof: preload above {floor:.1f} N for slip, below {ceiling:.1f} N for proof.')
    print(f'  Sleeve-only at 60% proof: {0.6*proof/area:.1f} MPa, 0.10 mm proud leaves {0.1-shortening:.4f} mm.')
drift = .050 + 50.8*tan(radians(.10))
print(f'Opposed 0.025 mm errors plus 0.10 deg drift: {drift:.4f} mm vs 0.1000 mm radial allowance.')
print('Rigid screens only. No preload prescription, material rating or containment credit.')
