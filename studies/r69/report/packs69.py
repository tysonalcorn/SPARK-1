# SPDX-License-Identifier: MIT
"""Independent EE69 energy bounds. Pass the EE69 tables directory."""
import csv
import math
from pathlib import Path
import sys


def read(name):
    with (Path(sys.argv[1]) / (name + '.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def one(rows, **keys):
    row, = [r for r in rows if all(r[k] == v for k, v in keys.items())]
    assert row['release'] == '0'
    return row


def check(value, expected):
    assert abs(value - float(expected)) < 0.00001, (value, expected)


dispatch = read('dispatch')
def trip(name, temp='mild', case='budget'):
    return one(dispatch, trip=name, condition=temp, pack='B30', case=case)


m = trip('mixed3')
growth = float(m['cap']) - 1.05 * max(float(m[r]) for r in ('DWh', 'UWh'))
check(growth, m['min5'])
stress = trip('mixed3', case='stress')
warm = trip('mixed4', 'warm')
print('Wh margins, mild 3h +5%, stress 3h drive, warm 4h upper:',
      *(round(v, 2) for v in (growth, float(stress['cap']) - float(stress['DWh']),
                             float(warm['cap']) - float(warm['UWh']))))

s = trip('survey')
cap, upper, peak = map(float, (s['cap'], s['UWh'], s['Upeak']))
ideal = one(read('ideal'), domain='U', case='budget', condition='mild', refills='2')
margin = 3 * cap - upper
charge = (upper - cap) * 60 / (54.6 * 5)
check(margin / 3, ideal['margin'])
check(charge, ideal['ideal_charge_min'])
waits = math.floor(margin * 3600 / (15 * peak)) + 1
assert waits == 36 and ideal['credit'] == '0'
doors = read('doors')
for n in (24, 48, 60):
    d = one(doors, profile='budget', mode='extra_wait', events=str(n))
    check(n * 15, d['extra_s'])
    demand = upper + n * 15 * peak / 3600
    check(demand, d['U'])
    assert math.ceil(demand / cap) == int(d['Usets']) and d['clear_approaches'] == '0'
print(f'Upper before exchanges: {margin:.2f} Wh over three packs, first excess wait {waits}, '
      f'48 waits {margin - peak / 5:.2f} Wh. Single-pack ideal refill {charge:.2f} min.')

cont = read('continuity')
for temp, expected in [('warm', 3), ('mild', 4), ('cold', 5)]:
    route = trip('survey', temp)
    c = float(route['cap'])
    rows = [one(cont, case='budget', condition=temp, staff_stops=str(i)) for i in range(5)]
    count = 1
    for rail in ('D', 'U'):
        wh = float(route[rail + 'Wh'])
        extra = float(rows[1][rail + 'Wh']) - wh
        # n packs must pay for the route and n-1 staffed stops on each rail.
        count = max(count, math.ceil((wh - extra) / (c - extra)))
        for i, row in enumerate(rows):
            check((i + 1) * c - wh - i * extra, row['spare_' + rail])
            check(float(route['minutes']) + i * 33, row['elapsed_min'])
            assert row['autonomous_credit'] == '0' and int(row['set_count']) == i + 1
    assert count == expected
    print(f"{temp}: {count} staffed pairs minimum, {float(rows[count-1]['elapsed_min']):.2f} min")
    if temp == 'mild':
        print('Three staffed pairs, spare Wh D/U:', rows[2]['spare_D'], rows[2]['spare_U'])

line = one(read('line'), T='0', time='180', contact='paired')
v, r = float(line['openV']), float(line['R'])
limit = 41.5 * (v - 41.5) / r
check(limit, line['capW'])
loaded = (v + math.sqrt(v*v - 4*r*peak)) / 2
assert loaded < 41.5 and limit < peak
print(f'Cold 180 s challenge: {limit:.2f} W at guard, {loaded:.3f} V if {peak:.2f} W sustained.')
