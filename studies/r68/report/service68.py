# SPDX-License-Identifier: MIT
"""EE67 stationary S host only. Run with one argument, the tables directory."""
import csv
import math
import sys
from pathlib import Path


def rows(name):
    with (Path(sys.argv[1]) / (name + '.csv')).open(encoding='utf-8') as f:
        data = list(csv.DictReader(f))
    assert data and all(r['release'] == '0' for r in data)
    return data


parts = {r['id']: r for r in rows('S_transfer0')}
box = {k: tuple(map(float, p['bounds'].split())) for k, p in parts.items()}
pan = box['D58_base']
mid = (pan[0] + pan[3]) / 2
assert len(parts) == 90 and mid == -13.5

# These losses remove whole tracks or whole transverse zones. The surviving
# footprint is a Cartesian product in the centerline contact model, so signed
# margins require only two interval tests. Never count empty spans as passing.
tracks = {}
zones = {}
for name, b in box.items():
    if name.startswith(('inner_', 'outer_')):
        track, zone, sign = name.split('_')
        axis = (track, int(sign))
        y = (b[1] + b[4]) / 2
        assert tracks.setdefault(axis, y) == y and b[5] == pan[2]
        assert zones.setdefault(int(zone), (b[0], b[3])) == (b[0], b[3])
assert len(tracks) == 4 and len(zones) == 12
assert all(f'{t}_{i}_{s}' in box for t, s in tracks for i in zones)
losses = {'full': (), 'inner': (), 'outer': (), 'one_side': (),
          'rear': range(8), 'fore': (10, 11)}
losses.update({f'shared_zone{i}': (i,) for i in zones})
reported = {(r['loss'], float(r['ag'])): r for r in rows('holding')
            if r['host'] == 'S_'}
out = {}
for case, absent in losses.items():
    ys = [y for (t, s), y in tracks.items()
          if t != case and not (case == 'one_side' and s < 0)]
    span = []
    for d in range(504):
        valid = []
        for i, (a, b) in zones.items():
            left, right = max(a + d, pan[0]), min(b + d, pan[3])
            if i not in absent and right - left >= 5:
                valid.append((left, right))
        if valid:
            span.append(min(mid - min(valid)[0], max(valid)[1] - mid,
                            -min(ys), max(ys)))
    for g in (0, .1, .2, .25):
        width = 20 + 93 * g
        row = reported[case, g]
        result = (504 - len(span), sum(v < width for v in span),
                  round(min(span) - width, 6))
        assert result == (int(row['support_void']), int(row['outside']),
                          float(row['min_mm'])), (case, g, result)
        out[case, g] = result

assert out['rear', .2] == (332, 172, -188.1)
assert out['fore', .2] == (0, 12, -11.9)
assert out['one_side', .2] == (0, 504, -81.6)
assert min(out[f'shared_zone{i}', .2][2] for i in zones) == 12.9
assert out['outer', .2][2] == 4.4 and out['outer', .25][1] == 504
print(len(out), 'S-host support rows matched at 504 offsets each')
print('Rear loss at 0.2g, empty / outside / minimum mm:', out['rear', .2])
print('Outer loss lateral zero margin, g:', round((tracks['inner', 1]-20)/93, 6))

# Two equal bores through a 3 mm wall. Infer the ideal shank radius from
# total volume less the 2.7 mm keeper head. Collar has a 3 mm blind end.
host = next(r for r in rows('hosts') if r['host'] == 'S')
assert int(host['n']) == 2423
bore = math.sqrt(float(host['removed_mm3']) / (6 * math.pi))
for s in ('-1', '1'):
    k, c = box['keeper'+s], box['collar'+s]
    head = ((k[4]-k[1])/2)**2 * 2.7
    shank = math.sqrt((float(parts['keeper'+s]['volume'])/math.pi-head)
                      / (k[3]-k[0]-2.7))
    collar = math.sqrt((((c[4]-c[1])/2)**2*(c[3]-c[0])
                        -float(parts['collar'+s]['volume'])/math.pi)
                       / (c[3]-c[0]-3))
    assert abs(bore-shank-.25) < 1e-7 and abs(collar-shank-.10) < 1e-7
pitch = box['keeper1'][1] - box['keeper-1'][1]
assert pitch == 154
for r in rows('register'):
    angle = math.radians(float(r['yaw']))
    lag = pitch * math.sin(angle)
    assert abs(lag - float(r['axial_lag'])) < 1e-7
    assert abs(bore-shank-lag/2-float(r['lateral'])-float(r['radial_worst'])) < 1e-7
for r in rows('endstop'):
    if r['host'] == 'S_':
        stop = box['stop'+r['Y']]
        gap = pan[0] - stop[3] - float(r['displacement'])
        assert pan[0]-stop[3] == 503
        assert abs(float(r['v']) - max(0, -gap)*(stop[4]-stop[1])*(pan[5]-pan[2])) < 1e-7
print('Keeper radial gaps (pan/collar mm):', round(bore-shank, 3), round(collar-shank, 3))
print('0.25 degree differential axial lag mm:', round(pitch*math.sin(math.radians(.25)), 4))
