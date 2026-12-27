# SPDX-License-Identifier: MIT
"""Independent L48 angular impulse and work check. Input is the L48 directory."""
import csv
import hashlib
import math
import sys
from pathlib import Path


def check(ok, label):
    if not ok:
        raise ValueError(label)


def match(x, y):
    check(math.isclose(float(x), y, abs_tol=1e-8), (x, y))


# L48 MOTION.md, dynamics46.py and analysis48.py. SI except reported degrees and ms.
J, w = 0.028, math.pi / 30
ratio = 93 / 8
stall = 300 * 9.80665e-5 * ratio
lag = (16 + 15 + 33) / 1000 + 60 / 16384
impulse = 4.085235735 * .06 * .012504
# Sustained bias, added angular impulse, pulse duration.
loads = dict(loss=(.02, 0, 0), bias=(.21, 0, 0), push=(.02, .24, .1),
             trap=(2.42, 0, 0), high=(4.95, 0, 0))
for name, gain in [('impact', 1), ('heavy', 1.55), ('upper', 1.85)]:
    loads[name] = (.21, impulse * gain, .003)


def solve(event, torque=stall, delay=lag, brake=.882, cut=None):
    """Closed form for these cases only. Stop must follow all torque changes."""
    bias, pulse, duration = loads[event]
    margin = brake - bias - (torque if cut is None else 0)
    if margin <= 0:
        return margin, None
    tc = cut or 0
    # Model finite drive, pulse and missing early braking as rectangular impulses
    # above the asymptotic resisting torque. Their first moments give total angle.
    t = (J*w + pulse + torque*tc + brake*delay) / margin
    check(max(delay, duration, tc) < t < 10, "outside analytic regime")
    moment2 = pulse*duration + torque*tc**2 + brake*delay**2
    angle = (margin*t*t - moment2)/(2*J)
    peak_t = max(delay, duration)  # only the strong push outlasts the brake delay
    peak = margin*(t-peak_t)/J
    def displacement(s):
        span = min(duration, s)
        drive_span = s if cut is None else min(s, tc)
        pulse_angle = pulse*(s-span/2)*(span/duration) if duration else 0
        return w*s + (bias*s*s/2 + torque*drive_span*(s-drive_span/2) + pulse_angle)/J
    heat = brake*(angle-displacement(delay))
    return margin, (1 + math.degrees(angle), 1000*t, heat, peak/w, J*peak*peak/2)


raw = (Path(sys.argv[1])/'short48.csv').read_bytes()
check(hashlib.sha256(raw).hexdigest() ==
      '3f21376bfefb36951a87cc4072f39307c8a7f97435572dd4b244f7acc52b8cac', "short48.csv pin")
paths = dict(stuck=(lag, .882, None), delay10=(lag+.010, .882, None),
             hot=(lag+.010, .441, None), trip=(lag, .882, lag-.023), **{'break': (0, 0, 0)})
seen = set()
inside = finite = 0
for r in csv.DictReader(raw.decode().splitlines()):
    path, event, drive = r['path'], r['event'], float(r['drive'])
    delay, brake, cut = paths[path]
    check(drive in ((0,) if path == 'break' else (stall, 2.68)), 'drive')
    seen.add((event, path, drive))
    for field, expected in [('J', J), ('rpm', 1), ('ms', delay*1000), ('B', brake),
                            ('cut_ms', -1 if cut is None else cut*1000), ('release', 0)]:
        match(r[field], expected)
    margin, result = solve(event, drive, delay, brake, cut)
    match(r['hold'], margin)
    valid = result is not None and result[0] <= 10
    match(r['inside'], int(valid))
    inside += valid
    finite += result is not None
    for i, field in enumerate(('deg', 'stop_ms', 'brake_J', 'peak_rpm', 'K')):
        if result is None:
            check(r[field] == '', field)
        else:
            match(r[field], result[i])
check(len(seen) == 72, 'case coverage')


def boundary(upper, angle):
    low = 0.0
    check(angle(low) < 10 < angle(upper), '10 degree bracket')
    for _ in range(52):
        mid = (low+upper)/2
        if angle(mid) <= 10:
            low = mid
        else:
            upper = mid
    return low


print(f"L48 matched {len(seen)} rows at 1 rpm and J={J} kg m2, {finite} finite, {inside} inside 10 deg.")
print(f"Ideal stall {stall:.6f} Nm, rated-point at 80% {110*9.80665e-5*ratio*.8:.6f} Nm.")
for event in ('impact', 'upper'):
    engagement = boundary(.080, lambda t: solve(event, delay=t)[1][0])
    ceiling = boundary(.4, lambda d: solve(event, torque=d)[1][0])
    trip = boundary(.020, lambda c: solve(event, torque=2.68, cut=c)[1][0])
    angles = [solve(event, delay=lag+d)[1][0] for d in (-.006, 0, .010)]
    print(event, "27/33/43 ms brake terms, total deg", '/'.join(f'{a:.4f}' for a in angles))
    print(f"  At stall, latest full brake step {1000*engagement:.3f} ms total,"
          f" {1000*(engagement-lag+.033):.3f} ms remaining after modeled 34.662 ms latency.")
    print(f"  At {lag*1000:.3f} ms, stuck ceiling {ceiling:.6f} Nm,"
          f" legacy 2.68 Nm ideal cut by {trip*1000:.3f} ms.")
print(f"Hot impact holding margin {solve('impact', brake=.441)[0]:.6f} Nm."
      " Rigid torque challenges only, no qualified stopping or hardware settings.")
