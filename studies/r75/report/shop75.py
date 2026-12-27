# SPDX-License-Identifier: MIT
"""Replay G74 results/ and G75 out/ cost and cut comparisons. Research only."""
import csv
import sys
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

old, new = map(Path, sys.argv[1:])


def read(folder, stem):
    with (folder / (stem + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    if not rows or any(r['release'] != '0' for r in rows):
        raise ValueError(stem)
    return rows


def check(test, label):
    if not test:
        raise ValueError(label)


# Match stock-axis lengths independently of the cutting order. The two
# 50.8 mm steel sleeve families have distinct orientations and bores.
axes = {
    ('463', '50.8', '50.8'): 'rail', ('106', '74.7', '92'): 'joined',
    ('50.8', '51.675', '15.875'): 'roof', ('50.8', '15.875', '100'): 'shield',
    ('509', '10.75', '43'): 'P9 rail', ('12', '65.7', '12'): '65.7 boss',
    ('8', '50.8', '8'): 'OD8 liner', ('10', '10', '50.8'): 'OD10 ID6.7 vertical',
    ('10', '50.8', '10'): 'OD10 ID7 keeper',
}
family = {tuple(map(D, dims)): name for dims, name in axes.items()}
weights = read(new, 'parts_mass')
parts = {r['part']: r for r in weights}
ref = read(new, 'reference')
check(len(ref) == len(weights) == len(parts) == 60 and
      {r['id'] for r in ref} == set(parts), 'occurrence IDs')
pieces = Counter()
kg = D(0)
for r in ref:
    b = list(map(D, r['bounds'].split()))
    dims = tuple(b[i+3] - b[i] for i in range(3))
    name = family[dims]
    pieces[name, max(dims)] += 1
    density = 7850 if name.startswith('OD10') else 2700
    w = parts[r['id']]
    mass = D(r['volume']) * density / D('1e9')
    check(D(w['density']) == density and abs(mass - D(w['kg'])) <= D('0.00000005')
          and D(w['change_from_frozen']) == 0, r['id'])
    kg += mass

bom = read(new, 'BOM')
priced = {r['item']: r for r in bom if r['scope'] == 'reference'}
stock = {k: r for k, r in priced.items() if r['sale_unit'].endswith(' mm stock')}
check(len(priced) == 16 and len(stock) == 7, 'reference lines')
for r in priced.values():
    check(D(r['reference_quantity']) * D(r['unit_price']) == D(r['extended']), r['item'])
cuts = read(new, 'cuts')
check(Counter((r['part'], D(r['nominal'])) for r in cuts) == pieces, 'cut families')
remaining, counts, length = {}, Counter(), D(0)
for r in cuts:
    item = r['stock']
    key = item, r['stick']
    blank = D(stock[item]['sale_unit'].split()[0])
    check(blank == D(r['blank_length']), item)
    if key not in remaining:
        remaining[key] = blank
        length += blank
    high = D(r['nominal']) + (D('.889') if r['part'].startswith('OD') else 0)
    check(high == D(r['high']) and D(r['kerf']) == 2 and D(r['face']) == 1, item)
    remaining[key] -= high + 3
    check(remaining[key] == D(r['remaining']) >= 0, item)
    counts[item] += 1
for k, r in stock.items():
    check(counts[k] == int(r['installed_or_used']) and
          sum(item == k for item, stick in remaining) == int(r['reference_quantity']), k)
print(f'G75 60 existing parts {kg:.6f} kg. {len(remaining)} blanks {length} mm, '
      f'{sum(remaining.values())} mm residual across different stock. '
      f'7362 spare length {remaining["7362","1"]} mm after 32 sleeves.')

# Include only the six-bolt vehicle subset, keeping optional, tool and
# off-vehicle scopes separate. Counts of open rows are scope-specific.
scopes = {'included_B44', 'plus_either_six', 'add_one_only',
          'vehicle_reference', 'vehicle_allowance', 'vehicle_open'}
prior = [r for r in read(old, 'BOM') if r['case'] in scopes]
work = {'shop', 'fluid', 'guard', 'inspect', 'joined6', 'machining'}
before = Counter()
quantities = Counter()
for r in prior:
    if r['extended_low'] == 'TBD' or r['row'] in work:
        continue
    k = {'nut': '6883'}.get(r['row'], r['row'])
    check(r['extended_low'] == r['extended_high'], k)
    before[k] += D(r['extended_low'])
    quantities[k] += D(r['quantity'])
after = {k: D(r['extended']) for k, r in priced.items()}
same = set(after) & set(before)
check(same == {'K','6538','6550','6883','M6120','inner','flush','boss'}, 'carry IDs')
for k in same:
    check(before[k] == after[k] and quantities[k] == D(priced[k]['reference_quantity'])
          and priced[k]['currency'] == ('CNY' if k == 'K' else 'USD'), k)
check(after['K'] == 9116 and quantities['K'] == 4, 'four integrated drive sets')
usd = sum(after.values()) - after['K']
prev = sum(before.values()) - before['K']
print(f'Carry once USD {sum(after[k] for k in same)-after["K"]:.2f} + CNY 9116. '
      f'G74 USD {prev:.2f} to G75 USD {usd:.2f} before labor, delta {usd-prev:+.2f}.')
for desc, retired, added in [
    ('angle', ['angle'], ['1006']), ('keeper', ['bar','ear','min'], ['1180']),
    ('spacers', ['sleeve'], ['7362']), ('liners', ['liner'], ['4100-0608-0200']),
    ('tube and backing', [], ['14952','1168']), ('washers', [], ['7741','4526'])]:
    print(f'{desc} USD {sum(after[k] for k in added)-sum(before[k] for k in retired):+.2f}')
check(sum(after[k] for k in stock) == D('341.73') and usd-prev == D('54.04'), 'bridge')
labor = read(new, 'labor')
for case in ['low', 'high']:
    owner = shop = bill = D(0)
    for r in labor:
        # Line hours already include all repetitions.
        hours = D(r[case+'_hours'])
        if r['rate'] == 'owner':
            owner += hours
        else:
            shop += hours
            amount = (hours * D(r['rate'])).quantize(D('.01'))
            check(amount == D(r[case+'_USD']), r['description'])
            bill += amount
    baseline = prev + sum(D(r['extended_'+case]) for r in prior if r['row'] in work)
    print(f'{case} shop {shop:.4f} h USD {bill:.2f}, owner {owner} h excluded. '
          f'G74 USD {baseline:.2f} to G75 USD {usd+bill:.2f}, '
          f'delta {usd+bill-baseline:+.2f}. Both plus CNY 9116.')
print('Open G75 rows', sum(r['scope']=='open' for r in bom),
      'including independent capture, cable pairs, pins and keeper washers.')
print('Reconcile existing rail stock, machining, consumables and owner time before '
      'applying any delta. Partial scenarios only. No purchase or fabrication release.')
