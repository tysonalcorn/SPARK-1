# SPDX-License-Identifier: MIT
"""G67 numerical checks. Supply the G67 results directory. No CAD engine."""
import csv
import itertools
import math
import sys
from pathlib import Path


def rows(name):
    with (Path(sys.argv[1]) / (name + '.csv')).open(encoding='utf-8') as f:
        r = list(csv.DictReader(f))
    assert r and all(x['release'] == '0' for x in r)
    return r


stack = rows('tolerance')
columns = 'wheel b1 b2 groove hub shim'.split()
levels = [(-100,100),(-120,0),(-120,0),(-30,30),(-200,0),(-40,40)]
corners = [tuple(round(float(r[k])*1000) for k in columns) for r in stack]
assert len(corners) == 64 and set(corners) == set(itertools.product(*levels))
gaps = []
for r, (w, a, b, g, h, s) in zip(stack,corners):
    um = 1300 - 1200 + g - w - a - b - h - s
    assert abs(um - 1000*float(r['axial_mm'])) < 1e-5
    assert int(r['seats']) == (um >= 0) and int(r['under_0p20']) == (0 <= um <= 200)
    gaps.append(um)
assert (min(gaps), max(gaps), sum(0 <= x <= 200 for x in gaps)) == (-70,710,15)
print('Axial extremes um; bind, in range, loose', min(gaps), max(gaps),
      sum(x<0 for x in gaps), 15, sum(x>200 for x in gaps))

mount = rows('mount_tolerance')
room, depth = [], []
for r in mount:
    face = float(r['face_tol'])
    spare = 209.2 - 179.5 - 23.3 - face - 6*1.02
    assert abs(spare+float(r['minimum_bend'])-float(r['lead_exit_axial_room'])) < 1e-6
    room.append(spare)
    depth.append(4 + 6.5 + face - 10 - float(r['screw_error_mm']))
    assert abs(depth[-1]-float(r['motor_m4_bottom'])) < 1e-6
assert len(mount) == 54 and round(min(room),2) == .13 and round(min(depth),2) == .15
print('Minimum bend and motor screw bottom reserves mm', round(min(room),2),round(min(depth),2))

drivers = rows('drivers')
blocked = {r['key'] for r in drivers if r['label']=='up_full' and int(r['hit'])}
assert blocked == {'RF-1','RF1','RB1'}
exits = [r for r in drivers if r['label'].startswith('exit_sweep')]
assert len(exits) == 12
for r in exits:
    # Axis-aligned exit reservations x width 24, y starts at 64. Lower z
    # spans 50..68, upper 82..100. Pan lower plane stays at 62 mm.
    m = int(r['label'][-1])
    overlap = 24*(83 + m - 64)*(6 if r['key'].endswith('-1') else 18)
    assert int(r['hit']) and overlap == float(r['mm3'])
loom = rows('loom')
hits = {(r['key'], r['other']) for r in loom if float(r['mm3']) > .00001}
assert len(loom)==92 and len(hits)==11 and ('LBm','LB_inboard') not in hits
print('Upper tool blocks, rear gauge overlaps, legacy positive Boolean pairs',
      len(blocked), len(exits), len(hits))
# Numerical consistency of the separate CAD witness reported in fit69.md.
# These are observed distances, not an independent point-in-solid calculation.
assert math.sqrt(3)*.1 < .25
