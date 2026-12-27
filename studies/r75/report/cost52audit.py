# SPDX-License-Identifier: MIT
"""L52 accounting and EE75 link checks. Arguments: L52 study, optional S70-G75 directory."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

root = Path(sys.argv[1])


def check(test, message):
    if not test:
        raise ValueError(message)


def table(name, folder=root):
    with (folder / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        data = list(csv.DictReader(f))
    check(data and all(r['release'] == '0' for r in data), name)
    return data


def close(x, y, tol='1e-10'):
    check(abs(x-D(y)) < D(tol), 'rounded arithmetic')


# Compare like-for-like geometry. The mass proxy has no loom or rework correction.
eye = table('edelta52')
check(len({r['id'] for r in eye}) == len(eye) == 14, 'eye occurrences')
grams = D(0)
for r in eye:
    new = D(r['new_mm3'])*D(r['density1'])/1000
    delta = new - D(r['old_mm3'])*D(r['density0'])/1000
    close(new, r['comparison_g'])
    close(delta, r['delta_proxy_g'])
    grams += delta
mass, = table('mass52')
close(grams/1000, mass['eye_delta_kg'])
kg = D(mass['L51_kg']) + grams/1000
close(kg, mass['proxy_kg'])
check(mass['cable_and_rework_adjustment'] == 'TBD', 'mass scope')
print(f'Eye {grams:+.6f} g, L52 {kg:.6f} kg before cable and rework.')

bom = table('BOM52')
by_id = {r['lot']: r for r in bom}
check(len(bom) == len(by_id) == 98, 'BOM IDs')
counts = Counter(r['currency'] for r in bom)
totals = Counter()
for r in bom:
    if r['currency'] == 'TBD':
        check(r['extended'] == 'TBD', r['lot'])
        continue
    value = D(r['orders'])*D(r['unit_or_pack'])
    check(value == D(r['extended']), r['lot'])
    totals[r['currency']] += value
summary = {(r['scope'],r['currency']): r for r in table('cost52')}
for c in counts:
    spec = summary['L52', c]
    check(int(spec['lines']) == counts[c], c)
    if c != 'TBD':
        check(D(spec['partial']) == totals[c], c)
change = totals['USD'] - D(summary['L51','USD']['partial'])
new_ids = {k for k in by_id if k.startswith(('L52-', 'J52-', 'U52-', 'T52-'))}
new_cost = sum(D(by_id[k]['extended']) for k in new_ids if by_id[k]['currency']=='USD')
check(new_cost == D('11.26') and change == new_cost-D('5.52'), 'replaced bushings')
print(f"L52 USD {totals['USD']} + GBP {totals['GBP']} + AUD {totals['AUD']}, "
      f"{counts['TBD']} unknown. L51 delta USD {change:+.2f} + AUD {totals['AUD']}.")

# EE75 comparison supplied by L52 only. Contact loss is a separate sensitivity.
groups = defaultdict(dict)
peak = D(0)
for r in table('contact52'):
    if r['assumed_each_contact_Ohm']!='0.04':continue
    v, loop, eff, power = (D(r[k]) for k in ('V','loop','eff','rail_W'))
    amps = (v-(v*v-4*loop*power/eff).sqrt())/(2*loop)
    close(amps, r['A'], '1e-7')
    close(amps*amps*loop, r['loss_wire'], '1e-7')
    close(amps*amps*D('.08'), r['pair_contactW40mOhm'], '1e-7')
    groups[r['kind'], v, loop, eff][r['pair']] = v*amps
    peak = max(peak, amps)
check(len(groups)==16 and all(set(g)=={'logic','motion'} for g in groups.values()), 'pairs')
draw = max(sum(g.values()) for g in groups.values())
print(f'L52 inherited loop worst simultaneous input {draw:.2f} W, largest single pair {peak:.3f} A. '
      'No independent EE75 BOM or pack-level credit.')

if len(sys.argv) > 2:
    merged = table('updated', Path(sys.argv[2]))
    lots = {r['lot']:r for r in merged}
    check(len(lots)==len(merged)==217, 'S70-G75')
    # Resolve both merged purchasing lots and prior requirements inside allowances.
    matches = Counter()
    for name in by_id.keys() - new_ids:
        key, = [k for k, r in lots.items() if k in (name,'50-'+name)
                or name in r['lines'] or name in r['linked_needs']]
        if by_id[name]['currency'] != 'TBD':
            matches[key] += D(by_id[name]['extended'])
            check(by_id[name]['currency']==lots[key]['cc'], key)
    for key, value in matches.items():
        check(D(lots[key]['low']) == D(lots[key]['high']) == value, key)
    # Replace the entire old link comparison, including the same receptacle once.
    kit = {'EE74/J0'+str(i) for i in range(1,5)}
    retired = kit | {'50-L44-095','50-L44-079','L51-030','L51-340'}
    check(retired <= lots.keys() and not new_ids.intersection(lots), 'disjoint swap')
    oldkit = sum(D(lots[k]['low']) for k in kit)
    check(oldkit == D('4.93') and D(lots['50-L44-095']['low']) == D('5.52'), 'priced retirements')
    remaining = [r for k,r in lots.items() if k not in retired]
    prices = [sum(D(r[side]) for r in remaining if r['cc']=='USD') + new_cost
              for side in ('low','high')]
    unknown = sum(r['cc']=='TBD' for r in remaining) + sum(by_id[k]['currency']=='TBD' for k in new_ids)
    print(f'{len(by_id)-len(new_ids)} L52 carryovers already linked. Retire USD {oldkit} kit '
          f'once. Conditional change USD {change-oldkit:+.2f} + AUD {totals["AUD"]}.')
    print(f'Unchanged allowances USD {prices[0]:.2f} to {prices[1]:.2f} + CNY 9116 + '
          f'GBP 15.12 + AUD 7.16. Literal swap leaves {unknown} unpriced rows before '
          'grouping. Reconcile USB, strain relief and shared machining. No release.')
