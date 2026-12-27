#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Usage: python3 packs71.py EE71_TABLES. Offline arithmetic on two frozen CSV files."""
import csv
import hashlib
from itertools import combinations
from pathlib import Path
import sys


def read(name, digest):
    path = Path(sys.argv[1]) / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8') as file:
        rows = list(csv.DictReader(file))
    assert rows and all(r['release'] == '0' for r in rows)
    return rows


work = read('work.csv', 'd97a9d8c9c2abc118facea5418e92bd353d9beabc445657a41fd5c46a3fe819e')
records = read('itinerary.csv', 'e47f334a6e0475c1077a9472eb43b571a3d8621c0b3d3161f25d18bc49f17f4d')
main_wh = 1355.4 - (29.281 - 26) * 39.5
rails = 'DUA'


def capacity(env, k):
    amount = 480 * .9 if k == 'A' else main_wh
    temp = {'warm': 1, 'mild': .85, 'cold': .65, 'agedCold': .65}[env]
    health = .7 if env == 'agedCold' else .8
    return amount * .8 * temp * health


def groups(model, route):
    rows = [r for r in work if r['model'] == model and r['route'] == route]
    result = {r['stage']: {k: float(r[k]) for k in 'tDUA'} for r in rows}
    assert rows and len(result) == len(rows)
    return result


def total(g, k):
    return sum(x[k] for x in g.values())


print('T51 research. D drive, U upper, A auxiliary. Separate supplies with 5% load growth.')
for route in ('mixed3', 'mixed4', 'survey'):
    g = groups('T51', route)
    wh = [total(g, k) for k in rails]
    assert abs(wh[2] - total(g, 't') / 3600 * (51 / .82 + 5.5)) < 1e-5
    balance = [capacity('mild', k) - 1.05 * total(g, k) for k in rails]
    delta = sum(wh) - sum(total(groups('stock', route), k) for k in rails)
    print(route, 'Wh before growth', *(round(v, 2) for v in wh),
          f'net vs stock {delta:+.2f} Wh, mild margins', *(round(v, 2) for v in balance))

# Grouped order only. Estimate each rail crossing independently before choosing the first.
deadlines = []
for k in rails:
    spare = capacity('mild', k) / 1.05
    elapsed = 0
    for stage, q in g.items():
        if q[k] > spare:
            deadlines.append(((elapsed + q['t'] * spare / q[k]) / 60, k, stage))
            break
        elapsed += q['t']
        spare -= q[k]
t, k, name = min(deadlines)
net = sum(max(0, -v) for v in balance)
print(f'Grouped survey reaches {k} reserve at {t:.2f} min in {name}. Net refill {net:.2f} Wh.')
print(f'Ideal 500 W net with no concurrent travel, no overhead: {total(g,"t")/60+net*.12:.2f} min.')


def leg(g, n, first, last, key):
    # Add startup and isolation once per leg. Each intervening station costs
    # two six-minute detours. Export and review belong solely to the last leg.
    recurring = ('start', 'localize', 'isolate')
    tail = ('retreat', 'review', 'authorized export')
    a = sum(g[x][key] for x in recurring)
    b = sum(g[x][key] for x in tail)
    per_room = (total(g, key) - a - b) / 24
    detour = 360 * g['interroom'][key] / g['interroom']['t']
    return a + n * per_room + b * last + (2 - first - last) * detour


def simulate(g, rooms, sets, env, delayed):
    # Queue one recharge at a time for each complete set of three independent packs.
    margins = []
    now = wait = port = 0
    charged = [0] * sets
    for i, n in enumerate(rooms):
        args = g, n, i == 0, i == len(rooms)-1
        for k in rails:
            wh = leg(*args, k) + delayed * g['hold'][k]
            margins.append((capacity(env, k) - 1.05 * wh - 2 * delayed, i+1, k))
        lag = max(0, charged[i % sets] - now)
        wait += lag
        now += lag + leg(*args, 't') / 60 + 30 * delayed
        if i+1 < len(rooms):
            now += 25
            if i + sets < len(rooms):
                port = max(now, port) + 420
                charged[i % sets] = port
    return min(margins), now, wait


checked = 0
for model in ('T51', 'T51all'):
    g = groups(model, 'survey')
    assert g['hold']['t'] == 1800
    for row in records:
        if row['model'] != model:
            continue
        rooms = tuple(map(int, row['order'].split('-')))
        assert sum(rooms) == 24 and row['autonomous'] == '0'
        args = g, rooms, int(row['sets']), row['env']
        (m, i, k), clock, delay = simulate(*args, False)
        (a, j, h), extended, _ = simulate(*args, True)
        assert (str(i), k, str(j), h) == tuple(row[f] for f in ('leg','rail','extra_leg','extra_rail'))
        for value, field in zip((m, a, clock, delay), ('worst_margin','extra30_2Wh','minutes','queued')):
            assert abs(value - float(row[field])) < 1e-5, (model, rooms, field)
        checked += 1
        if rooms == (7,6,6,5) and row['env'] == 'mild':
            print(f"{model} {row['sets']} staffed sets 7/6/6/5: {k}{i} {m:+.2f} Wh, {clock:.2f} min."
                  f" With 30 min extra and 2 Wh per rail per leg: {h}{j} {a:+.2f} Wh, {extended:.2f} min.")
    # Exhaust all adjacent whole-room partitions into four legs of at most eight.
    # Maximum numbers of rooms are computed for a single leg independently.
    ceilings = []
    for first, last in ((True, False), (False, False), (False, True)):
        def guarded(n):
            return all(1.05 * (leg(g, n, first, last, k) + g['hold'][k]) + 2
                       <= capacity('mild', k) for k in rails)
        ceilings.append(max(n for n in range(1, 9) if guarded(n)))
    print(model, 'mild ceilings with extra hold, first/middle/final:', *ceilings)
    for delayed in (False, True):
        fits = same_floor = count = 0
        best = -float('inf')
        for cuts in combinations(range(1, 24), 3):
            rooms = tuple(b-a for a,b in zip((0,)+cuts, cuts+(24,)))
            if max(rooms) > 8:
                continue
            margin = simulate(g, rooms, 4, 'mild', delayed)[0][0]
            count += 1
            fits += margin >= 0
            same_floor += margin >= 0 and 8 in cuts and 16 in cuts
            best = max(best, margin)
        assert count == 161
        print(f'{model} extra hold {30*delayed} min per leg: {fits}/{count} mild splits fit,'
              f' {same_floor} with mandatory floor breaks, best margin {best:+.2f} Wh.')
assert checked == 80
print('80 frozen scheduling rows match. Added hold clocks recomputed with charging overlap.')
print('Room proportionality omits real routes. No docking, autonomy or operation qualified.')
