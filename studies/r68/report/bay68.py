# SPDX-License-Identifier: MIT
"""Compare S63-P snapshots with EE68, passing the studies/r68 directory."""
import csv
import math
import sys
from pathlib import Path

root = Path(sys.argv[1])
ee = root / 'EE68/hardware/electrical/ee68'


def read(path):
    with path.open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    assert rows and all(r['release'] == '0' for r in rows)
    return rows


def table(name):
    return read(ee / 'tables' / (name + '.csv'))


def index(path):
    return {r['id']: tuple(float(r[k]) for k in 'xyzXYZ') for r in read(path)}


early = index(ee / 'basis/P_Pindex.csv')
final = index(root / 'S63/studies/s63/out/Pindex.csv')
pan = [float(v) for v in next(r for r in table('travel0') if r['id'] == 'D58_base')['bound'].split()]
assert pan[1] == -83 and pan[4] == 83
for d, y in [(early, 73.7), (final, 86.2)]:
    assert d['D58_base'][1:5:3] == (-83, 83)
    for axle in 'FB':
        assert math.isclose(d['L'+axle+'_housing'][1], y)
        assert math.isclose(d['R'+axle+'_housing'][4], -y)
    print('Housing gap and pan side residual mm', 2*y, round(y-pan[4], 3))


def pairs(d):
    # Strict box overlap only for the moving keeper hardware vs rear housings.
    hits = set()
    for r in table('travel0'):
        if not r['id'].startswith(('keeper', 'collar', 'joint', 'screw')):
            continue
        a = list(map(float, r['bound'].split()))
        for k in ['LB_housing', 'RB_housing']:
            b = d[k]
            if all(max(a[j], b[j]) < min(a[j+3], b[j+3]) for j in range(3)):
                hits.add(r['id']+'/'+k)
    return hits


old = {r['test']: r for r in table('Pservice')}
other = {r['test']: r for r in table('service') if r['host'] == 'G66_G66B'}
assert pairs(early) == set(old['raised0']['names'].split()) == set(old['installed']['names'].split())
assert len(pairs(early)) == 8 and not pairs(final)
assert set(old['raised250']['names'].split()) == {
    a+'/'+b for a in ('D58_base', 'strap1') for b in ('LB_housing', 'RB_housing')}
assert all(other[k]['hits'] == '0' for k in ('installed','raised0','raised250','raised500','corridor_0.5'))
print('Eight earlier keeper hardware pairs. Zero on the final housing bounds.')

# EE68 uses additive small-angle expansions in yaw, pitch and roll.
sweep = table('egress_sweep')
assert len(sweep) == 12 and all(x['objects']=='16' and x['hits']=='0' for x in sweep)
r = min(sweep, key=lambda x: float(x['min_dist']))
assert (float(r['tilt']),float(r['offset'])) == (.5,2)
t = math.radians(float(r['tilt']))
half = pan[4] + t * ((pan[3]-pan[0])/2 + 46.5 + t*((pan[3]-pan[0])/2 + t*pan[4]))
gaps = [round(final['LB_housing'][1] - half - m, 3) for m in (1,2)]
assert gaps == [.434,-.566] and round(float(r['min_dist']),3) == 3.651
print('Wire set minimum mm', r['min_dist'], 'housing bounds at +1 and +2 mm', gaps)
