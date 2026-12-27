# SPDX-License-Identifier: MIT
"""Partial four-wheel cost and stock audit. Supply G76 out/ and G77 out/."""
import csv
import sys
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

first, second = map(Path, sys.argv[1:])


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read(folder, name):
    with (folder / (name + '.csv')).open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    check(rows and all(row['release'] == '0' for row in rows), name)
    return rows


# Verify the new schedule against each physical assignment, including the
# two products sharing mill stock 1180 and the two bores sharing 44r.5.
plan = read(first, 'stock_plan')
cuts = read(second, 'cut_list')
check(len(plan) == len(cuts) == len({r['id'] for r in cuts}) == 60, 'part IDs')
blanks, counts = {}, Counter()
for p, r in zip(plan, cuts):
    check(all(r[k] == v for k, v in p.items()), r['id'])
    stock, stick = r['stock'], r['stick']
    span = D(r['nominal']) + (D('.889') if r['part'].startswith('OD') else 0)
    check(span == D(r['high']) and (r['kerf'], r['face']) == ('2','1'), 'cut')
    key = stock, stick
    left = blanks.get(key, D(r['blank_length'])) - span - 3
    check(left == D(r['remaining']) >= 0, 'remnant')
    blanks[key] = left
    counts[stock] += 1
check(len(blanks) == 9 and len(counts) == 7, 'stock totals')
rows = read(second, 'BOM')
bom = {r['item']:r for r in rows}
check(len(rows) == len(bom) == len({r['prior'] for r in rows}) == 18, 'BOM crosswalk')
for k, r in bom.items():
    check(r['mapped_quantity'] == r['installed_or_used'] and
          D(r['reference_quantity'])*D(r['unit_price']) == D(r['extended']), k)
    if k in counts:
        check(int(r['mapped_quantity']) == counts[k] and
              int(r['reference_quantity']) == sum(s == k for s,i in blanks), k)
check(set(counts) <= set(bom), 'missing stock')
usable = D(bom['44r.5']['sale_unit'].split()[0])*D('25.4') - D('25.4')
left = blanks['44r.5','1']
pitch = D('51.689')+3
check(usable - counts['44r.5']*pitch == left < pitch, 'one inch unallocated')
print(f'60 assignments, 7 stocks, 9 lengths. Steel {usable} mm budget, {left} mm left, '
      f'{pitch-left} mm short of one more high-span cut.')

# R75 public comparison constants. The second square tube for the upper pair
# was outside the lower scope and is already in the S70-G75 vehicle ledger.
base, upper = D('379.95'), D('45.47')
offers = read(first,'BOM')
for r in offers:
    if r['ext_USD'] != 'TBD':
        check(D(r['price_qty'])*D(r['unit_USD']) == D(r['ext_USD']), r['item'])
    if r['case'] in ('instead','candidate'):
        new = bom[r['item']]
        check(new['prior'] == r['ref'] and r['use'] == new['installed_or_used'] and
              D(r['ext_USD']) == D(new['extended']), 'offer match')
check(bom['K']['currency'] == 'CNY' and D(bom['K']['extended']) == 9116 and
      bom['K']['mapped_quantity'] == '4', 'four integrated sets')
value = lambda k: D(bom[k]['extended'])
check(upper == value('14952'), 'upper tube reference')
steel = D('43.74') - value('44r.5')
bolts = D('13.20') - value('6550')
swap = base - steel - bolts
candidate = swap + value('1TY35') + value('T3555004')
check(candidate == sum(value(k) for k,r in bom.items() if r['currency']=='USD'), 'partial')
angle, = [D(r['ext_USD']) for r in offers if r['case']=='stock_risk']
thick = candidate - value('1006') + angle
prices = dict(frozen=base, material_comparison=swap, including_pin_and_washer=candidate,
              thick_stock_option=thick)
for r in read(first,'scenarios'):
    price = prices[r['scenario']]
    check(price == D(r['new_partial_USD']) == base+D(r['delta_USD']) and
          D(r['unchanged_index_CNY']) == 9116, 'scenario')
    print(f"{r['scenario']} USD {price:.2f}, with upper tube {price+upper:.2f}, "
          f"vehicle delta {price-base:+.2f}. Plus CNY 9116 once.")

labor = read(first,'labor')
for r in labor:
    for side in ('low','high'):
        check((D(r['rate'])*D(r[side+'_hours'])).quantize(D('.01')) ==
              D(r['shop_'+side+'_USD']), 'shop allowance')
    check((r['rate'], r['owner_low_h'], r['owner_high_h']) == ('90','5.5','11'), 'labor')
rate = D('90')
print(f'At USD 90/h the steel saving alone buys {steel*3600/rate/counts["44r.5"]:.2f} '
      f'extra seconds per sleeve. With pins and washers break-even requires '
      f'{(candidate-base)*60/rate/counts["1006"]:.3f} minutes saved per root.')
for r in labor:
    price = thick if r['option'] == 'oversize_faces' else candidate
    changes = [price-base+D(r['shop_'+side+'_USD'])-ref
               for side,ref in [('low',1725),('high',3729)]]
    print(f"{r['option']} matched shop and stock deltas USD {changes[0]:+.2f}, {changes[1]:+.2f}")
print('Allowances only. No credit for unproven cycle savings. Excludes owner time, '
      'optional tools, bundled contacts, landed costs, retention and qualification.')
