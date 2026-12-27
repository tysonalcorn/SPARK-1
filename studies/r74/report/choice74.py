# SPDX-License-Identifier: MIT
"""G73 catalog, installed count, and coil sensitivities. Supply the study root.

Uses recorded comparison facts only. Nominal dimensions, inferred annular
sections and electrical scenarios are neither supplier approval nor a BOM quote.
"""
import csv
from decimal import Decimal as D
from hashlib import sha256
from math import isclose, pi, sqrt
from pathlib import Path
import sys


def check(actual, expected):
    if actual != expected:
        raise ValueError((actual, expected))


def near(value, ref):
    if not isclose(float(value), float(ref), abs_tol=1e-6, rel_tol=0):
        raise ValueError((value, ref))


def rows(folder, name, digest):
    data = (folder / (name + '.csv')).read_bytes()
    check(sha256(data).hexdigest(), digest)
    records = list(csv.DictReader(data.decode('utf-8').splitlines()))
    check({r['release'] for r in records}, {'0'})
    return records


def installed(face, bom, kinco):
    selected = [r for r in bom if r['case'] != 'excluded alternative only']
    check((len(selected), len(bom) - len(selected)), (33, 11))
    check([r['row'] for r in selected if r['case'] == 'add_one_only'], ['joined6'])

    # Two orthogonal sleeve families. Infer inside diameters from the
    # installed volumes assuming straight cylindrical tube stock.
    for tag, axis, qty, bore in [('tube', 2, 24, 6.7), ('limiter', 1, 8, 7.0)]:
        tubes = [p for p in face if p['id'][3:].startswith(tag)]
        check(len(tubes), qty)
        for p in tubes:
            b = list(map(float, p['extents'].split()))
            length = b[axis + 3] - b[axis]
            near(length, 50.8)
            near(b[3] - b[0], 10)
            near(sqrt(10**2 - 4 * float(p['mm3']) / (pi * length)), bore)
        print('%s: %d x 50.8 = %.1f mm net, inferred 10/%.1f mm' %
              (tag, qty, qty * length, bore))

    for tag, item in [('tube', 'tube'), ('up', '6550'), ('wn', '6883'),
                      ('flat', 'flat'), ('flange', '6538'), ('pin', 'loc'),
                      ('limiter', 'M6120'), ('wheel', 'K')]:
        actual = sum(r['id'][3:].startswith(tag) for r in face)
        check(actual, sum(D(r['quantity']) for r in selected if r['row'] == item))
    refs = [r for r in selected if r['extended_low'] != 'TBD']
    unknown = [r for r in selected if r['extended_low'] == 'TBD']
    check((len(unknown), len({r['row'] for r in unknown})), (15, 13))
    check([r['row'] for r in refs if r['currency'] == 'CNY'], ['K'])
    cny = D(kinco['bare_reference'].split()[1]) * 4
    check(cny, sum(D(r['extended_low']) for r in refs if r['currency'] == 'CNY'))
    usd = [r for r in refs if r['currency'] == 'USD']
    planning = {'shop', 'fluid', 'guard', 'inspect', 'joined6'}
    for band, expected in [('low', '1157.71'), ('high', '2370.21')]:
        def subtotal(test):
            return sum(D(r['extended_' + band]) for r in usd if test(r))
        stock = subtotal(lambda r: r['row'] not in planning | {'min'})
        minimum = subtotal(lambda r: r['row'] == 'min')
        allowance = subtotal(lambda r: r['row'] in planning)
        delta = subtotal(lambda r: r['case'] != 'included_B44')
        check(stock + minimum + allowance, D(expected))
        print(f'{band}: USD {stock:.2f} stock + {minimum:.2f} minimum + '
              f'{allowance:.2f} scenarios = {expected} plus CNY {cny}; '
              f'includes USD {delta:.2f} six-tie increment')
    print('15 TBD rows (13 distinct line IDs). 11 alternatives excluded.')


def compare(face, products):
    check(len(products), 12)
    check({r['demonstrated_independent_arrest'] for r in products.values()}, {'0'})
    bounds = {p['id']: list(map(float, p['extents'].split())) for p in face}
    baseline = bounds['LF_wheel']
    center = (baseline[4] + baseline[1]) / 2
    rail = bounds['R1']
    model = products['MTA WDD140E-BB']
    check((model['mass_kg'], model['bare_reference']), ('TBD', 'TBD'))
    radius = float(model['diameter']) / 2
    torque, speed = map(float, model['point'].replace(' Nm at ', ' ').split()[:2])
    omega = 60 / radius
    rpm = omega * 30 / pi
    print('E-BB 60 mm/s: %.3f rpm (%.3f%% of rating), %.3f W shaft at %.2f Nm.'
          % (rpm, 100 * rpm / speed, torque * omega, torque))
    # Shield and keeper datums from G73 sizing assumptions. These are
    # dimensional filters only. No substitute supplier solid is modeled.
    outside = center + float(model['tread_width']) / 2
    gap = 261.7 - outside
    near(gap, 0.2)
    rise = float(model['floor_top']) - rail[2]
    inner = outside - float(model['axial'])
    print('E-BB shield %.2f mm, +0.25 outward leaves %+.2f mm. Inner Y %.1f mm; '
          'top seat %.1f mm above rail underside.' % (gap, gap - 0.25, inner, rise))
    print('External controller required. 12 Nm is holding torque. Crawl and emergency duty open.')


def coils(records, products):
    # The inherited break-even watts are an input to a coil-only sensitivity.
    # Keep the upstream allowance fixed when varying replacement efficiency.
    check(len(records), 12)
    check({r['drive_replacement_included'] for r in records}, {'0'})
    for index in (1, 2):
        product = products[f'Ketterer 3213.00-{index}XX1']
        radius = float(product['diameter']) / 2
        roof = 153 - radius - sqrt(radius**2 - 6.6**2)
        tokens = product['brake'].split()
        pull = float(tokens[tokens.index('PWM') - 2])
        steady = float(tokens[tokens.index('PWM') + 1])
        tests = [r for r in records if r['scenario'] == f'K{index}']
        check(sorted(int(r['example_pickups']) for r in tests), [0, 60, 240, 600])
        for row in tests:
            hours = float(row['release_hours'])
            n = int(row['example_pickups'])
            t = n * float(row['example_seconds']) / 3600
            near(steady, row['steady_W'])
            factor = 4 * 1.05
            draw = factor * ((hours - t) * steady + t * pull)
            budget = factor * hours * float(row['coil_break_even']) / 0.89
            near(factor * (pull - steady) * t / 0.89, row['pickup_Wh'])
            near(budget - draw / 0.89, row['margin_Wh'])
            if n == 240:
                print('K%d roof %+.2f mm; 240 events: break-even %.3f%%; '
                      'at 89%% %+.3f Wh, at 88%% %+.3f Wh' %
                      (index, roof, 100 * draw / budget, budget - draw / 0.89,
                       budget - draw / 0.88))
    print('No replacement drive credit. The MTA 12 W illustration is not a rated coil draw.')


def main(root):
    folder = root / 'results'
    face = rows(folder, 'face', 'd415497f151b04e32edc4903c5a6ffde0a6e0d75db8045143ed37f86d50b0b08')
    bom = rows(folder, 'BOM', '713cbb44b5ad05815d5dceebf74b33bb54ed23489a86990729f7f9d47d7da603')
    products = rows(folder, 'products', 'b6e227bdd3233bc962dafb3b7ab0e5ff9e9e40e244aef703303e9e72856910ba')
    power = rows(folder, 'coil', '59913a4c02b4b1c60a152a9d2b6fc128433e46194f9ca8d2c61f0e746103e7b9')
    table = {r['part']: r for r in products}
    installed(face, bom, table['B44 Kinco 3110700186'])
    compare(face, table)
    coils(power, table)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -B choice74.py path/to/studies/g73')
    main(Path(sys.argv[1]))
