# SPDX-License-Identifier: MIT
"""EE70 independent energy bounds. Run with the tables directory as the sole argument."""
import csv
from itertools import combinations
from pathlib import Path
import sys


def read(name):
    with (Path(sys.argv[1]) / (name + '.csv')).open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    assert rows and all(r['release'] == '0' for r in rows)
    return rows


def check(a, b):
    assert abs(a - float(b)) < 1e-5, (a, b)


stages = read('stages')
caps = read('capacity')
cuts = read('partition')
factor = 1.05


def phases(case, trip):
    return sorted((r for r in stages if (r['config'], r['route']) == (case, trip)),
                  key=lambda r: int(r['idx']))


def energy(rows, rail):
    return sum(float(r[rail]) * float(r['t']) / 3600 for r in rows)


def bound(case, trip, climate):
    profile = phases(case, trip)
    stored, = [r for r in caps if (r['case'], r['trip'], r['climate']) == (case, trip, climate)]
    cap = float(stored['dispatch'])
    d, u = (energy(profile, k) for k in 'DU')
    check(d, stored['D'])
    check(u, stored['U'])
    margin = cap - factor * max(d, u)
    check(margin, stored['worst5'])
    print(f'{case} {trip} {climate}: drive {d:.2f}, upper {u:.2f}, least margin {margin:+.2f} Wh')
    return cap, d, u


_, old, _ = bound('prior', 'mixed3', 'mild')
_, new, _ = bound('nano', 'mixed3', 'mild')
print(f'Drive reduction before growth {old-new:.2f} Wh')
bound('nanoAdverse', 'mixed3', 'mild')
bound('nano', 'mixed4', 'warm')
cap, _, upper = bound('nano', 'survey', 'mild')
route = phases('nano', 'survey')
seconds = sum(float(r['t']) for r in route)

# Infer how many whole rooms each type of leg can cover on each rail.
# A non-final leg returns and isolates, the next starts and localizes again.
start = [r for r in route if r['stage'] in ('start', 'localize')]
end = [r for r in route if r['stage'] in ('retreat', 'review', 'authorized export', 'isolate')]
isolated, = [r for r in end if r['stage'] == 'isolate']
road, = [r for r in route if r['stage'] == 'interroom']
work = [r for r in route if r not in start + end]
extra = 20 + 12 + sum(float(r['t']) for r in start + [isolated]) / 60
need = {}
for role in ('first', 'middle', 'last'):
    fixed = start + (end if role == 'last' else [isolated])
    minutes = 12 if role == 'middle' else 6
    for rooms in range(1, 9):
        need[role, rooms] = factor * max(
            energy(fixed, k) + minutes * float(road[k])/60 + rooms * energy(work, k)/24
            for k in 'DU')
    print(role, 'room ceiling', max(n for n in range(1, 9) if need[role, n] <= cap))

# Cut the sequence of 24 rooms at distinct boundaries. No more than eight per leg.
for n in range(3, 7):
    scores = {'any': [], 'floor': []}
    roles = ['first'] + ['middle'] * (n-2) + ['last']
    for stops in combinations(range(1, 24), n-1):
        rooms = [b-a for a, b in zip((0,) + stops, stops + (24,))]
        if max(rooms) > 8:
            continue
        draw = max(need[x] for x in zip(roles, rooms))
        scores['any'].append(draw)
        if 8 in stops and 16 in stops:
            scores['floor'].append(draw)
    for scheme, values in scores.items():
        row, = [r for r in cuts if r['model'] == 'nano' and r['type'] == scheme
                and r['climate'] == 'mild' and r['n'] == r['pairs'] == str(n)]
        assert len(values) == int(row['options']) and row['feasible_operationally'] == '0'
        margin = cap - min(values)
        elapsed = seconds / 60 + (n-1) * extra
        check(margin, row['margin5'])
        check(elapsed, row['minutes'])
        print(f'{n} precharged pairs, {scheme}: {margin:+.2f} Wh, {elapsed:.2f} min, '
              f'{sum(x <= cap for x in values)}/{len(values)} splits fit energy only')

print(f'Upper demand reduction for one mild pair: {100*(1-cap/(factor*upper)):.2f}%')
