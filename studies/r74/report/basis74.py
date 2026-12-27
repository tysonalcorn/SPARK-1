# SPDX-License-Identifier: MIT
"""S69 scope reconciliation. Supply the S69 study root. No CAD or host required.

The G73 station amount is a carried comparison from choice74.py, not an
additional purchase. S69 totals are scenario data, not supplier quotes.
"""
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys


def check(got, expected):
    if got != expected:
        raise ValueError((got, expected))


def read(root, name, checksum):
    data = (root / 'out' / (name + '.csv')).read_bytes()
    check(sha256(data).hexdigest(), checksum)
    rows = list(csv.DictReader(data.decode('utf-8').splitlines()))
    check({r['release'] for r in rows}, {'0'})
    return rows


def run(root):
    ledger = read(root, 'ledger', '2bf5959396a76975a4b17ef5014e745708350b2ee44c4a5f4d2406a45fcd6066')
    parts = read(root, 'mass', 'a37b6eebe51d42ae8f7307b3184e9f5efb01bb72ff338e0861b3cb8f6e587c18')
    totals = read(root, 'totals', 'cc4e911e91cc0a213692d6beae20c95de736df5f493850ed1ec34f264a788ede')

    # Re-evaluate each density calculation and isolate the two test-only lots.
    grams = {'tool': D(0), 'pins': D(0), 'sample': D(0)}
    for r in parts:
        mass = D(r['g_per_cc']) * D(r['mm3']) / 1000
        check(abs(mass - D(r['g'])) < D('0.000001'), True)
        key = 'sample' if r['id'] == 'artifact' else (
            'pins' if r['id'].startswith('K69_pin') else 'tool')
        grams[key] += mass
    # Keep all six electrical rows. A dictionary keyed by term would lose five.
    electrical = [D(r['kg']) for r in ledger if r['term'] == 'EE73']
    check(len(electrical), 6)
    check(sum(electrical), D('2.15091509'))
    items = {r['term']: D(r['kg']) for r in ledger if r['term'] != 'EE73'}
    check(items['load'], D('-0.5'))
    check(abs(grams['tool'] / 1000 - items['open']) < D('1e-8'), True)
    article = sum(items.values()) + sum(electrical)
    check(round(article, 6), D('127.685679'))
    print(f"S69 nominal {article:.6f} kg incl {sum(electrical):.6f} kg electrical. "
          f"Collapsing repeated EE73 keys would omit {sum(electrical[:-1]):.6f} kg.")
    test = article + (grams['pins'] + grams['sample']) / 1000
    print(f"Tool {grams['tool']:.3f} g included. Pins {grams['pins']:.3f} g and "
          f"sample {grams['sample']:.3f} g give {test:.6f} kg before external supports.")
    print(f"Restoring 500 g instead gives {article - items['load']:.6f} kg. "
          "No rated payload or home lifting credit.")

    table = {r['scope']: r for r in totals}
    article_cost = table['article']
    check((article_cost['lines'], article_cost['open_rows']), ('234', '109'))
    check(D(article_cost['CNY']), D(9116))
    check(D(article_cost['GBP']), D('15.12'))
    outside = ['fixture', 'tools', 'test', 'validation']
    for band, corner, extra in [('USD_low', '1157.71', '1198.21'),
                                ('USD_high', '2370.21', '2774.21')]:
        check(table['owner'][band], 'TBD')
        full = D(article_cost[band])
        add = sum(D(table[s][band]) for s in outside)
        check(add, D(extra))
        print(f'{band}: article {full:.2f} incl G73-equivalent corners {corner}; '
              f'other article {full - D(corner):.2f}. '
              f'Separate allowances {add:.2f} incl fixture {table["fixture"][band]}. '
              f'Partial combined {full + add:.2f}.')
    print('CNY 9116 counted once plus GBP 15.12. 109 open article rows include '
          'overlap and retirements. Owner labor unknown. No complete cost or release.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -B basis74.py path/to/studies/s69')
    run(Path(sys.argv[1]))
