# SPDX-License-Identifier: MIT
"""Independent S63-P service, free-wheel stop and three-contact checks."""
import csv
import math
import sys
from pathlib import Path


def rows(name):
    with (Path(sys.argv[1]) / (name + '.csv')).open(encoding='utf-8') as f:
        data = list(csv.DictReader(f))
    assert data and all(r['release'] == '0' for r in data)
    return data


service = rows('withdraw')
for phase, n, blocked in [('drive46', 16, 0), ('drive155', 16, 8),
                          ('nominal', 56, 0), ('large-', 56, 36)]:
    group = [r for r in service if r['phase'] == phase]
    assert len(group) == n and sum(int(r['hits']) > 0 for r in group) == blocked
    if phase == 'drive155':
        assert {r['blockers'] for r in group if int(r['hits'])} == {'D58_pack', 'D58_base'}
    print(phase, 'blocked / sampled', blocked, n)

# One round locator centered. The second slot only provides relief along pitch.
radial = (6.10 + 6.00 - 2 * 5.996) / 2
angle = math.degrees(math.asin(radial / 78))
tips, room = [], []
for r in rows('Ptol'):
    assert float(r['pitch']) <= .24
    tips.append(9.5 + float(r['angle']) + float(r['bar']) - float(r['screw']))
    room.append(radial - abs(78 * math.sin(math.radians(float(r['deg'])))))
    assert abs(tips[-1] - float(r['tip_to_rotor'])) < 1e-8
    assert abs(room[-1] - float(r['register_room'])) < 1e-8
assert (len(tips), sum(t < 0 for t in tips), sum(a < 0 for a in room)) == (486, 18, 324)
print('Rotor tip min mm, centered clock limit degrees', round(min(tips), 4), round(angle, 6))

mass = {r['pose']: r for r in rows('Pmass')}
weight = float(mass['sizing']['kg']) * 9.80665
faults = rows('reserve')


def shares(r, pose, shift):
    # 374 mm wheelbase, 483 mm track. Transfer from slope + demand.
    center = mass[pose]
    h = 348 if pose == 'park' else float(center['z'])
    x = float(center['x']) + float(r['dx']) + int(r['sign']) * h * shift
    y = float(center['y']) + float(r['dy'])
    front, left = (x + 198)/374, (y + 241.5)/483
    side = left if r['fault'][0] == 'L' else 1 - left
    other_axle = 1 - front if r['fault'][1] == 'F' else front
    return side, other_axle


for grade in (.02, .05):
    ok, torque, margins = [], [], [[], [], []]
    for r in faults:
        if float(r['grade']) != grade:
            continue
        a = grade + .05
        side, rest = shares(r, 'park', a)
        if r['mode'] == 'free' and float(r['target_g']) == .05:
            # Zero yaw fixes side demand. On the failed side only one wheel
            # can apply torque. Intact opposite pair can share proportionally.
            mu = .6 if r['fault'][0] == 'L' else float(r['muR'])
            ok.append(mu * rest >= 1.5 * a)
            assert ok[-1] == bool(int(r['force_feasible'])) and int(r['if2']) == 0
            t = 1.5 * a * side * weight * .075
            assert t > 2
            if ok[-1]:
                assert abs(t - float(r['min' + r['fault'][0] + '_Nm'])) < 1e-7
                torque.append(t)
        if r['mode'] == 'detach' and float(r['target_g']) == 0 and r['fault'] == 'RF':
            # Across the surviving diagonal the two remaining shares must fit.
            for v, (p, shift) in zip(margins, [('park', a), ('park', grade), ('sizing', grade)]):
                s, b = shares(r, p, shift)
                v.append((b - s) / math.hypot(1/374, 1/483))
            assert (margins[0][-1] >= 0) == bool(int(r['support']))
    assert len(ok) == 144 and sum(ok) == (123 if grade == .02 else 108)
    assert len(margins[2]) == 36 and max(margins[2]) < 0
    print('Grade', grade, 'free feasible / 144, peak surviving Nm', sum(ok), round(max(torque), 3))
    print('RF hold support / 36: published, grade-only, sizing grade-only',
          [sum(x >= 0 for x in v) for v in margins],
          'sizing mm', [round(f(margins[2]), 3) for f in (min, max)])

transient = rows('pulse')
for mode, t, stopped in [('free', 2, 256), ('side', 10, 0)]:
    cases = [r for r in transient if r['mode'] == mode and float(r['assumption_Nm']) == t]
    assert len(cases) == 256 and sum(float(r['rest_since_s']) > 0 for r in cases) == stopped
    print(mode, t, 'Nm, settled / 256, maximum yaw degrees', stopped,
          round(max(float(r['maxYaw_deg']) for r in cases), 3))
