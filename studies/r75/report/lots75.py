# SPDX-License-Identifier: MIT
"""R75 research only. Run with S70 parts/, S70-G75/, G75 out/ in that order."""
import csv
import sys
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

parts, bridge, g75 = map(Path, sys.argv[1:])
sides = ('low', 'high')


def check(test, label):
    if not test:
        raise ValueError(label)


def read(folder, name):
    with (folder / (name + '.csv')).open(newline='', encoding='utf-8-sig') as f:
        data = list(csv.DictReader(f))
    check(data and all(r['release'] == '0' for r in data), name)
    return data


def by_lot(folder, name):
    data = read(folder, name)
    index = {r['lot']: r for r in data}
    check(len(index) == len(data), name)
    return index


def money(r):
    return tuple(D(r[s]) for s in sides)


def usd(lots, keys):
    # Unknowns are tracked separately. No currency conversion or zero pricing.
    return tuple(sum(D(lots[k][s]) for k in keys if lots[k]['cc'] == 'USD') for s in sides)


base = by_lot(parts, 'lots')
rev = by_lot(bridge, 'updated')
removed = by_lot(bridge, 'removed')
check((len(base), len(rev), len(removed)) == (208, 217, 22), 'lot counts')
check(base.keys() - rev.keys() == removed.keys(), 'removed IDs')
for k in base.keys() & rev.keys():
    for field in ('kind', 'required', 'order_units', 'cc', 'low', 'high'):
        check(rev[k][field] == base[k][field], k)
# Two old lines are partly removed. Preserve four head screws and two upper rails.
retained = {'M6-6550': 'M6-head', '63-S53': 'C-pair'}
for k, r in removed.items():
    check(r['currency'] == base[k]['cc'], k)
    for s in sides:
        saved = D(rev[retained[k]][s]) if k in retained else D(0)
        check(D(base[k][s]) == D(r[s]) + saved, k)
check(int(base['M6-6550']['required']) == 28 ==
      int(rev['G75-6550']['required']) + int(rev['M6-head']['required']), 'M6 count')
check(all(D(rev['C-pair'][s])*2 == D(base['63-S53'][s]) for s in sides),
      'proportional upper machining allowance')

# Match only the priced G75 vehicle lines, including a second full tube length.
bom = read(g75, 'BOM')
refs = {r['item']: r for r in bom if r['scope'] == 'reference'}
stock = {'G75-' + i for i in refs}
for i, row in refs.items():
    item = rev['G75-' + i]
    mult = 2 if i == '14952' else 1
    check(int(item['order_units']) == int(row['reference_quantity'])*mult and
          int(item['required']) == int(row['installed_or_used'])*mult and
          row['currency'] == item['cc'] and
          money(item) == (D(row['unit_price'])*int(item['order_units']),)*2, i)
check([k for k, r in rev.items() if r['cc'] == 'CNY'] == ['G75-K'] and
      rev['G75-K']['required'] == '4' and money(rev['G75-K']) == (9116, 9116) and
      money(base['63-S1']) == (9116, 9116), 'integrated drives')
for lots in (base, rev):
    check([money(r) for r in lots.values() if r['cc'] == 'GBP'] == [(D('15.12'),)*2],
          'GBP reference')
tube = read(bridge, 'tube_cut')
length = D(refs['14952']['sale_unit'].split()[0])
left = {}
for r in tube:
    j = r['stick']
    check(r['SKU'] == '14952' and (r['kerf_mm'], r['facing_mm']) == ('2','1'), 'tube')
    left[j] = left.get(j, length) - D(r['finished_mm']) - 3
    check(left[j] == D(r['remnant_mm']) >= 0, r['body'])
check(len(tube) == 4 and left == {'1':D('287.2'), '2':D('541.2')}, 'tube plan')
print('Two 1219.2 mm sticks leave 287.2 and 541.2 mm. Four drives CNY 9116 once.')

shop = set()
for i, r in enumerate((x for x in read(g75, 'labor') if x['rate'] != 'owner'), 1):
    key = 'G75-W' + str(i)
    shop.add(key)
    check(rev[key]['item'] == r['description'] and money(rev[key]) ==
          tuple((D(r[s+'_hours'])*D(r['rate'])).quantize(D('.01')) for s in sides), key)
d70 = {'D70-pin','D70-capbolt','D70-nut','D70-print','D70-verify'}
check(rev.keys() - base.keys() == stock | shop | d70 | set(retained.values()), 'addition IDs')
links = read(bridge, 'open_links')
targets = set(k for r in links for k in r['related_S70'].split())
check(len(links) == 11 and {r['G75'] for r in links} ==
      {r['item'] for r in bom if r['scope'] == 'open'} and targets <= rev.keys(), 'crosswalk')
check(len(targets) == 12 and {k for k in targets if rev[k]['cc'] != 'TBD'} == {'63-S57'},
      'panel allowance overlap')
unknown = Counter(r['kind'] for r in rev.values() if r['cc']=='TBD')
check(unknown == {'requirement':77, 'stock_unpriced':10}, 'unpriced')
check(all(r['low'] == r['high'] == 'TBD' for r in rev.values() if r['cc']=='TBD'), 'unknowns')
print('217 lots, 87 unresolved. 11 G75 open links map to 12 existing lots including panel allowance.')

# NOX minimum was a burden. Group it with the retired keeper stock, not shop time.
old_stock = {k for k in removed if base[k]['kind']=='stock_reference' or k=='63-G-min'}
for idx, s in enumerate(sides):
    def retired(keys):
        return sum(D(removed[k][s]) for k in keys if removed[k]['currency']=='USD')
    stock_change = usd(rev, stock)[idx] - retired(old_stock)
    work_change = usd(rev, shop)[idx] - retired(removed.keys() - old_stock)
    delta = stock_change + work_change
    d = usd(rev, d70)[idx]
    full = usd(rev, rev)[idx]
    check(full == usd(base, base)[idx] + delta + d, 'total ' + s)
    check(delta == (D('660.61'), D('1137.11'))[idx], 'G75 delta')
    print(f'{s} G75 USD stock incl old minimum {stock_change:+.2f}, work and other '
          f'burdens {work_change:+.2f}, net {delta:+.2f}. D70 separately {d:+.2f}. '
          f'Partial USD {full:.2f} + CNY 9116 + GBP 15.12.')
print('Shop time is an allowance. Check upper setup sharing and consumables. '
      'No owner labor charge or procurement release.')
