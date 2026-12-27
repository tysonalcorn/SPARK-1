# SPDX-License-Identifier: MIT
"""Audit the S71-B estimate with the EE76 annotations. Argument: S71 out/."""
import csv
import sys
from collections import Counter
from decimal import Decimal as D
from pathlib import Path


def check(condition, label):
    if not condition:
        raise ValueError(label)


def table(stem):
    with (Path(sys.argv[1]) / (stem + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    check(rows and all(r['release'] == '0' for r in rows), stem)
    return rows


rows = table('BOM76')
lots = {r['lot']: r for r in rows}
check(len(rows) == len(lots) == 225, 'lot IDs')
kinds = Counter(r['kind'] for r in rows)
check(kinds == dict(stock_reference=115, machining=15, material=4,
                    already_budgeted=4, pool_review=3, requirement=77,
                    stock_unpriced=6, identity_conflict=1), 'scope')
for r in rows:
    if r['cc'] == 'TBD':
        check(r['low'] == r['high'] == 'TBD', r['lot'])
        if r['kind'] in ('pool_review', 'already_budgeted'):
            check(lots[r['cost_parent']]['cc'] == 'USD', 'overlap')
    else:
        check(r['kind'] in ('stock_reference','machining','material')
              and 0 <= D(r['low']) <= D(r['high']), r['lot'])
print('225 lots: 115 stock, 19 allowances, 4 covered, 3 pool reviews, '
      '84 unresolved (77 requirements, 6 unpriced, 1 disputed lock).')


def amount(key):
    r = lots[key]
    check(r['low'] == r['high'], key)
    return D(r['low'])


def qty(key):
    return int(lots[key]['required'])


foreign = [(r['cc'], amount(r['lot'])) for r in rows if r['cc'] not in ('TBD','USD')]
check(sorted(foreign) == [('AUD',D('7.16')), ('CNY',9116), ('GBP',D('15.12'))], 'currencies')
check(qty('G75-K') == 4 and amount('G75-K') == 4*2279 and
      qty('63-S18') == 2 and amount('63-S18') == 2*D('649.99'), 'drives and packs')
check(qty('G75-6550') == 24 and qty('M6-head') == 4 and
      all(amount(k) == D('.53')*qty(k) for k in ('G75-6550','M6-head')), 'common bolt tier')
check(qty('73-D3') == 8 and [D(lots['73-D3'][s]) for s in ('low','high')] ==
      [8*D('89.14'),8*D('93.21')], 'sensor snapshots')
print('Four drive kits, two pack bundles, 28 shared-SKU bolts. Eight sensors '
      'span USD 713.12 to 745.68. Tier availability unproven.')

# The cut map is an alternate blank assignment, not a second parts list.
cuts = table('lower_stock')
check(len(cuts) == 62 and all(len({r[k] for r in cuts}) == 62
      for k in ('id','native_index','STEP','G77_item')), 'cut identities')
counts = Counter(r['comparison_stock'] for r in cuts)
sticks = Counter(k for k,j in {(r['comparison_stock'],r['stick']) for r in cuts})
for key, n in counts.items():
    lot = 'G75-' + ('7362' if key == '44r.5' else key)
    check(n == qty(lot) and sticks[key] == int(lots[lot]['order_units']), lot)
check(counts['14952'] == 4 and sticks['14952'] == 2 and counts['44r.5'] == 32, 'stock')
extra = amount('G75-14952') / 2
lower = sum(amount(k) for k,r in lots.items() if k.startswith('G75-')
            and r['kind']=='stock_reference' and r['cc']=='USD') - extra
# Fixed cross-references from the G76/G77 comparison audited by price76.py.
# Replace 7362 once. The lower price on 6550 is already in both scopes.
alternate = lower - amount('G75-7362') + D('26.98') + D('18.62') + D('10.40')
check(extra == D('45.47') and lower == D('379.47') and
      all(qty(k)==8 and lots[k]['cc']=='TBD' for k in ('72-loc','63-G-ears')), 'proxies')
print(f'60 lower assignments plus two upper tubes. Upper stick USD {extra} already '
      f'included. Lower USD {lower} or {alternate}, net {alternate-lower:+.2f}.')

scenarios = {r['scenario']:r for r in table('scope')}
for side in ('low','high'):
    category = Counter()
    for r in rows:
        if r['cc']=='USD':
            category[r['kind']] += D(r[side])
    total = sum(category.values())
    for name, price in [('parked_ledger',lower), ('G76_pin_washer',alternate)]:
        ref = scenarios[name]
        check(price == D(ref['lower_USD']) and (total+price-lower).quantize(D('.01')) ==
              D(ref['vehicle_'+side+'_USD']), name)
    print(f"{side} USD stock {category['stock_reference']:.2f}, machining "
          f"{category['machining']:.2f}, materials {category['material']:.2f}, "
          f"partial {total:.2f}, alternate {total+alternate-lower:.2f}")
print('All totals plus CNY 9116, GBP 15.12 and AUD 7.16. Shop time assumed.')
refs = [r for r in rows if r['EE76_refs']]
proxy = [r for r in refs if r['comparison_only_USD']]
check(len(refs) == 71 and sum(len(r['EE76_refs'].split()) for r in refs) == 75 and
      len(proxy) == 4 and all(r['cc']=='TBD' for r in proxy), 'EE76 coverage')
check(sum(D(r['comparison_only_USD']) for r in proxy) == D('141.48'), 'excluded proxies')
print('EE76 compares 75 references on 71 rows. USD 141.48 excluded. '
      'Retain the installed comparison. No qualification, purchase or assembly release.')
