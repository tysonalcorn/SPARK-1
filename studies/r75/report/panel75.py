# SPDX-License-Identifier: MIT
"""Research arithmetic only. Arguments: G74 results/ then G75 out/."""
import csv
import itertools
import sys
from decimal import Decimal as D
from pathlib import Path

old, new = map(Path, sys.argv[1:])


def read(folder, name):
    with (folder / name).open(encoding='utf-8-sig', newline='') as f:
        data = list(csv.DictReader(f))
    if not data or any(r['release'] != '0' for r in data):
        raise ValueError(name)
    return data


def check(test, label):
    if not test:
        raise ValueError(label)


# Strict positive clearance at both ends. The seated reference is not a
# withdrawal pose. Zero overlap in a Boolean test does not exclude tangency.
fits = read(new, 'panel_fit.csv')
labels = {'frozen': 'G74', 'stock_old_rail': 'NBK_unmodified',
          'stock_bore_compare': 'NBK_fresh'}
bounds = {}
for r in fits:
    name = labels[r['layout']]
    x, tip, collar = map(D, (r['mm'], r['tip_clearance'], r['remaining_to_keeper']))
    interval = x-tip, x+collar
    check(bounds.setdefault(name, interval) == interval, r['part'])
    check((collar < 0) == (D(r['mm3']) > 0), 'keeper interference')
for layout in labels:
    rows = [r for r in fits if r['layout'] == layout and D(r['mm']) == D('4.2')]
    check(len(rows) == len({r['part'] for r in rows}) == 8, layout)
    print(layout, 'keeper overlaps at 4.2 mm', sum(D(r['mm3']) > 0 for r in rows), '/8')
# Extra 2 mm of thread consumes 2 mm of available neck on the old backing.
a, b = bounds['NBK_unmodified']
bounds['Accu_6thread'] = a, b-2
limits = read(new, 'panel_limits.csv')
check(len(limits) == 20, 'sensitivity matrix')
for r in limits:
    a, b = bounds[r['layout']]
    t, eps = D(r['travel']), D(r['error_each'])
    # Travel, seat and length affect both ends in opposite directions.
    # Face enters tip alone. Thread and keeper affect the collar alone.
    gaps = []
    for travel, seat, length, face, thread, keeper in itertools.product((-eps, eps), repeat=6):
        shift = travel + seat - length
        gaps.append((t-a+shift-face, b-t-shift-thread+keeper))
    check(min(x for x,y in gaps) == D(r['tip_min']) and
          min(y for x,y in gaps) == D(r['collar_min']) and
          len(gaps) == int(r['cases']) and
          sum(min(g)>0 for g in gaps) == int(r['both_positive']), r['layout'])
    if eps == D('.05'):
        # Robust interval (a+4e, b-5e) exists only below (b-a)/9.
        print(r['layout'], 'positive at +/-0.05 mm', r['both_positive'],
              f"/64, signed travel window {b-a-9*eps:.3f} mm")
print('20 sets reproduced. Fresh backing at +/-0.10 mm has no robust travel setting'
      f' (signed width {bounds["NBK_fresh"][1]-bounds["NBK_fresh"][0]-D(".90"):.3f} mm).')

# Nominal transverse 8.3 mm hole through both 3.175 mm webs, axis
# 10.8 mm below the top. Centroid moves away from the critical top fiber.
wall, = read(old, 'wall.csv')
h, w, d, depth = 50.8, 3.175, 8.3, 10.8
gross = (h**4-(h-2*w)**4)/12
removed = 2*w*d
area = h*h-(h-2*w)**2-removed
offset = h/2-depth
shift = removed*offset/area
net = gross-removed*(offset**2+d**2/12)-area*shift**2
z0, z = gross/(h/2), net/(h/2+shift)
loss = 100*(1-z/z0)
for k, v in [('Zgross',z0), ('Znet',z), ('net_mm4',net), ('percent_Z_reduction',loss)]:
    check(abs(float(wall[k])-v)<1e-6, k)
print(f'Local section modulus {z0:.2f} to {z:.2f} mm^3 (-{loss:.2f}%).')
pairs = {}
for r in read(new, 'bending.csv'):
    stress = float(r['moment_Nm'])*1000/float(r['Z'])
    check(abs(stress-float(r['peak_MPa']))<1e-6, 'stress')
    key = r['case'], r['kg'], r['side_share'], r['xcg']
    pairs.setdefault(key, {})[r['layout']] = stress
changes = [100*(p['after']/p['before_skin_bores']-1) for p in pairs.values()]
print(f'{sum(x>1e-5 for x in changes)}/{len(pairs)} paired beam cases increased peak '
      f'stress, maximum increase {max(changes):.2f}%. Verify local bore and keeper '
      'tolerances, preload and fatigue separately. No hardware release.')
