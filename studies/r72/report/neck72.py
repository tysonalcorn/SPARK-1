# SPDX-License-Identifier: MIT
"""Independent work-energy replay of L49 slack49. Rigid sensitivity only."""
from pathlib import Path
import csv
import hashlib
from math import pi, degrees, sqrt, isclose
import sys


def require(test, reason):
    if not test:
        raise ValueError(reason)


def match(row, key, value):
    field = row[key]
    require(field == '' if value is None else isclose(float(field), value, abs_tol=1e-8), key)


raw = (Path(sys.argv[1]) / 'slack49.csv').read_bytes()
require(hashlib.sha256(raw).hexdigest() ==
        '1320968044280d37d03edea7d2498c00938309c1ecf7dc834678527658dbe23c', 'input changed')
# MOTION.md and limits49.py. Torque in Nm, output pitch radius in mm.
J, radius = .028, 120/pi
drive_ref, brake_ref = 300*9.80665e-5*93/8, 2*.22*4*.80
seen, finite, inside = set(), 0, 0
reference = {}
for row in csv.DictReader(raw.decode().splitlines()):
    key = tuple(float(row[k]) for k in ('k', 'rpm', 'late', 'brake', 'motor', 'play_mm'))
    gain, rpm, late, B, D, play = key
    seen.add(key)
    w = rpm*pi/30
    delay = (16+15+10+23+late)*.001 + 60/(16384*rpm)
    impulse = gain*.06*4.085235735*.012504
    T = D + .21
    # Angular impulse and its first moment at the nominal brake step.
    v = w + (T*delay + impulse)/J
    travel = w*delay + (T*delay**2/2 + impulse*(delay-.0015))/J
    free = play/radius
    # Work done by the drive during backlash increases the kinetic energy.
    energy = J*v*v/2 + T*free
    end_v = sqrt(2*energy/J)
    match(row, 'takeup_ms', 2000*free/(v+end_v))
    ideal = total = None
    if B > T:
        finite += 1
        ideal = 1+degrees(travel + J*v*v/(2*(B-T)))
        total = 1+degrees(travel + free + energy/(B-T))
        # Extra stopping angle per radian of slack is B/(B-T).
        if rpm == 1 and isclose(D, drive_ref) and isclose(B, brake_ref) and gain == 1.85:
            cap = (10-ideal)*pi/180*radius*(B-T)/B
            reference[late, play] = ideal, total, cap, (1000*delay)
    match(row, 'ideal', ideal)
    match(row, 'total', total)
    ok = total is not None and total <= 10
    inside += ok
    match(row, 'inside', int(ok))
    match(row, 'release', 0)
require(len(seen) == 486, 'grid')
print(f'L49 slack grid: {len(seen)} matched, {finite} finite, {inside} within 10 deg.')
print(f'Upper pulse, 1 rpm, assumed {brake_ref:.3f} Nm brake and {drive_ref:.6f} Nm persistent drive.')
for late in (0, 10, 30):
    ideal, total, cap, delay = reference[late, 1.89]
    bound = f'{cap:.3f} mm' if cap >= 0 else 'none even taut'
    print(f'{delay:.3f} ms: taut {ideal:.3f} deg, 1.89 mm {total:.3f} deg, modeled 10 deg play limit {bound}.')
print('Broken belt loses braking. Assumed torque, delay and free travel are unqualified.')
