# SPDX-License-Identifier: MIT
"""L53 standalone and conditional S71-B prices. Arguments: L53 root, EE76 tables/, S71 out/."""
import csv
import sys
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

head, ee, vehicle = map(Path, sys.argv[1:])


def check(test, label):
    if not test:
        raise ValueError(label)


def index(folder, stem, column):
    with (folder / (stem + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    items = {r[column]:r for r in rows}
    check(len(rows) == len(items) and all(r['release']=='0' for r in rows), stem)
    return items


h = index(head,'BOM53','lot')
e = index(ee,'cost','code')
s = index(vehicle,'BOM76','lot')
check((len(h),len(s)) == (98,225), 'scope')
# R75 L52 stationary comparison. No old file or side ledger required.
prior = {'USD':D('446.3629'), 'GBP':D('15.12'), 'AUD':D('7.16')}
remaining = Counter()
priced = Counter()
inherited = Counter()
fresh = {}
for lot,r in h.items():
    cc = r['currency']
    if cc=='TBD':
        check(r['extended']=='TBD', lot)
        remaining[r['disposition']] += 1
        continue
    value = D(r['orders'])*D(r['unit_or_pack'])
    check(value==D(r['extended']), lot)
    priced[cc] += value
    if r['disposition']=='prior':
        inherited[cc] += value
    else:
        check(cc=='USD', lot)
        fresh[lot] = value
check(inherited==prior and sum(remaining.values())==39, 'baseline')
check(set(fresh)=={'L44-069','J52-W','J52-A','L49-320','L50-356'}, 'new lots')
delta = sum(fresh.values())
print(f"L53 USD {priced['USD']} + GBP {priced['GBP']} + AUD {priced['AUD']}. "
      f"USD {delta:+.2f} against L52, 39 lines lack a standalone extension.")

# Group the two controller and two isolator rows at their shared purchasing lots.
def station_id(key):
    match, = [i for i,r in s.items() if key == i or '50-'+key == i
              or any(t.split('/')[-1] in (key, '50-'+key)
                     for t in (r['lines']+' '+r['linked_needs']).split())]
    return match


carry = Counter()
for lot,r in h.items():
    sid = station_id(lot)
    if r['disposition']=='prior':
        check(s[sid]['cc']==r['currency'],sid)
        carry[sid] += D(r['extended'])
    if lot in fresh:
        check(s[sid]['cc']=='TBD',sid)
diff = {k:v-D(s[k]['low']) for k,v in carry.items() if v!=D(s[k]['low'])}
check(diff=={'50-L50-355':D('.06')}, 'inherited price difference')
check(D(s['50-L50-154']['low'])==D('1.84') and h['L50-154']['extended']=='TBD','NL6')
print('Use the S71 price on six 6539 screws (USD 0.90 vs 0.96) and retain its '
      'USD 1.84 NL6 allocation once.')

shared = D(0)
for key,code in [('L44-069','L44/L44-069'), ('J52-W','W76a'), ('J52-A','W76b'), ('T52-G','Y76')]:
    source = e[code]
    onboard = s[station_id(key)]
    amount = D(source['order_units'])*D(source['unit_reference'])
    check(source['currency']=='USD' and code in onboard['EE76_refs'].split() and
          amount==D(source['extension'])==D(onboard['comparison_only_USD']),code)
    if key=='T52-G':
        check(amount==D('.76') and h[key]['extended']=='TBD',key)
        continue
    check(amount==fresh[key],key)
    shared += amount
print(f'EE76 overlap USD {shared:.2f}, excluding Y76. Mechanical references '
      f'USD {delta-shared:.2f}. These five amounts are outside S71 base pricing.')
# Hypothetical partial only. Do not reprice shared hardware or retire open checks.
totals = [sum(D(r[side]) for r in s.values() if r['cc']=='USD') + delta
          for side in ('low','high')]
print(f'If all five are adopted once: USD {totals[0]:.2f} to {totals[1]:.2f} '
      '+ CNY 9116 + GBP 15.12 + AUD 7.16. Same allowances. No release.')
