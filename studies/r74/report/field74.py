# SPDX-License-Identifier: MIT
"""EE74 audit of modeled energy and recorded price references. No host required."""
import csv
from decimal import Decimal as D
from hashlib import sha256
from math import isclose
from pathlib import Path
import sys


def check(a, b):
    if a != b:
        raise ValueError((a, b))


def near(a, b):
    if not isclose(float(a), float(b), abs_tol=1e-6, rel_tol=0):
        raise ValueError((a, b))


def data(folder, table, expected):
    raw = (folder / (table + '.csv')).read_bytes()
    check(sha256(raw).hexdigest(), expected)
    rows = list(csv.DictReader(raw.decode('utf-8').splitlines()))
    check({r['release'] for r in rows}, {'0'})
    return rows


def energy(profile, reserve):
    check((len(profile), len(reserve)), (198, 36))
    for r in reserve:
        seq = [s for s in profile if s['mode'] == r['mode'] and s['route'] == r['route']]
        check([int(s['index']) for s in seq], list(range(len(seq))))
        total = sum(float(s['s']) for s in seq)
        # The modeled 5 percent demand factor applies on each separate rail.
        # Integrate the partial last interval, including full-route negative margins.
        first, rail = total, 'end'
        margin = []
        for bus in 'DU':
            capacity = float(r['each'])
            sec = wh = 0.0
            for s in seq:
                watts, duration = float(s[bus]), float(s['s'])
                segment = watts * duration / 3600
                if wh < capacity / 1.05 <= wh + segment:
                    hit = sec + (capacity / 1.05 - wh) * 3600 / watts
                    if hit < first:
                        first, rail = hit, bus
                sec += duration
                wh += segment
            near(wh, r[bus + 'Wh'])
            margin.append(capacity - 1.05 * wh)
            near(margin[-1], r[bus + 'margin'])
        near(first / 60, r['min_to_reserve'])
        check(rail, r['bound'])
        if r['mode'] == 'carry gross' and r['env'] == 'mild':
            print('%s D/U margins %+.3f / %+.3f Wh; sum %+.3f Wh; %s first %.3f/%.3f min'
                  % (r['route'], *margin, sum(margin), rail, first / 60, total / 60))
    print('36 model rows matched. Summing margins is a bound only. No rail transfer assumed.')


def price(bom, stages):
    by_code = {r['code']: r for r in bom}
    check((len(by_code), len(bom)), (97, 97))
    check(sum(not r['partial'] for r in bom), 28)
    for r in bom:
        if r['partial']:
            check(D(r['pack_price']) * D(r['packs']), D(r['partial']))
    check({r['stage'] for r in stages}, {r['stage'] for r in bom})
    for group in stages:
        block = [r for r in bom if r['stage'] == group['stage']]
        check(len(block), int(group['lines']))
        check(sum(not r['partial'] for r in block), int(group['open']))
        for currency in ('USD', 'EUR'):
            subtotal = sum(D(r['partial']) for r in block if r['currency'] == currency)
            check(subtotal, D(group[currency] or '0'))
    # Earlier S69 price crosswalk, expressed solely with EE74 codes. Match
    # complete inherited references, including alternatives, not procurement lots.
    aliases = {'X01', 'payload/COMP-03', 'payload/USB-04', 'U8', 'U9'}
    shared = [r for r in bom if r['currency'] == 'USD' and
              (r['stage'] in ('S', 'reserve', 'unrated', 'alternateDC') or r['code'] in aliases)]
    carried = sum(D(r['partial']) for r in shared)
    check(carried, D('3484.94'))
    difference = D(by_code['X01']['partial']) - D(by_code['P01']['partial'])
    print('97 lines, 28 open. Pi board substitution USD %+.2f. No dual supply.' % difference)
    print(f'{len(shared)} S69-mapped references USD {carried:.2f} incl existing pack pair '
          f'USD {D(by_code["power/S265"]["partial"]):.2f}. No additive total or savings.')
    print('Head references excluded from overlap. Keep alternatives, fixtures and currencies separate.')


def run(root):
    t = root / 'tables'
    energy(data(t, 'profile', 'e9822d302d11bfa30c56ae2017167c2612af9ae6e5800136e734d5b0728d0476'),
           data(t, 'reserve', 'e8ea9a17fa830b242956eeb9a61009e0d2bf2e6ebaefae40d50ca447964488b8'))
    price(data(t, 'bom', '1f727d5f2d3f87055656555e9869c5f1fd25103ce68d4b7e40332cecd4d3a457'),
          data(t, 'stage_cost', 'dfae08ffb31b9d7c3aad1c8f69dd3e2ad033f7d0e4d1253922966f07650114bd'))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -B field74.py path/to/hardware/electrical/ee74')
    run(Path(sys.argv[1]))
