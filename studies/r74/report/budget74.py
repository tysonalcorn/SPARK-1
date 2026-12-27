"""R74 stationary L51 ledger replay. Usage: python3 -B budget74.py PATH_TO_L51
Digital comparisons only. All cross-study constants are fixed reference values,
not imports or estimates of complete vehicle cost.
"""
import csv
import sys
from decimal import Decimal as D
from pathlib import Path

root = Path(sys.argv[1])


def rows(name, scope=None):
    with (root / name).open(encoding='utf-8-sig', newline='') as f:
        result = [r for r in csv.DictReader(f) if scope is None or r['scope'] == scope]
    if not result or any(r['release'] != '0' for r in result):
        raise ValueError(name)
    return result


mass = rows('mass51.csv')
assert [D(r['incomplete_allowance']) for r in mass] == [0, D('.69'), D('1.74')]
base = D(mass[0]['previous'])
delta = D(mass[0]['delta'])
for r in mass:
    old = base + D(r['incomplete_allowance'])
    assert abs(old - D(r['previous'])) < D('1e-12')
    assert D(r['delta']) == delta and abs(old + delta - D(r['head'])) < D('1e-12')
print(f'F50 to L51 change {delta*1000:+.3f} g at matched allowances. '
      'L51 kg ' + ', '.join(f"{D(r['head']):.4f}" for r in mass))

cost, = rows('cost51.csv', 'stationary')
priced = int(cost['rows']) - int(cost['unknown'])
assert (priced, int(cost['unknown'])) == (48, 38)
usd, gbp = D(cost['USD']), D(cost['GBP'])
print(f'48 reference rows USD {usd} and GBP {gbp}, 38 unresolved before allowances')
# S69 ledger comparison for F50. Replace the previous scope, including GBP once.
previous = {'lean': D('2068.7729'), 'planning': D('5075.7729')}
allow = rows('allow51.csv', 'stationary')
assert sorted(r['case'] for r in allow) == sorted(previous)
for r in allow:
    shop = D(r['shop_h']) * D(r['rate'])
    assert shop == D(r['shopUSD'])
    scenario = usd + D(r['poolUSD']) + shop
    diff = scenario - previous[r['case']]
    print(f"{r['case']} partial USD {scenario:.2f} + GBP {gbp}, "
          f"USD {diff:+.2f} vs F50. Owner {r['owner_h']} h excluded.")

# EE74 H priced references USD 202.4989 include J01-J04. The remaining
# electronics include L44-113 (31.71) absent from the stationary L51 ledger.
# Cross-check against 31 matching L44 lines 062-068,087-095,098-112.
ee74 = {'0430250800': (1, '.99'), '0430200800': (1, '.93'),
        '0430300007': (7, '.20'), '0430310007': (7, '.23')}
links = rows('LINK51.csv')
kit = {r['mpn']: r for r in links if r['scope'] == 'optional'}
assert len(kit) == 4 and kit.keys() == ee74.keys()
for r in links:
    assert D(r['qty']) * D(r['price_USD']) == D(r['extended_USD'])
assert all(int(kit[k]['qty']) == q for k, (q, p) in ee74.items())
new = sum(D(r['extended_USD']) for r in kit.values())
prior = sum(q * D(p) for q, p in ee74.values())
shared = D('202.4989') - prior - D('31.71')
assert shared == D('165.8589')
print(f'EE74 H shared USD {shared} already included. Optional link USD {new:.2f} '
      f'vs EE74 USD {prior:.2f}, one kit only.')
alt, = (r for r in links if r['scope'] == 'price comparison only')
assert alt['parent'] == 'L48-238' and D(alt['extended_USD']) == 20
print('L48-238 USD 20 out-of-stock comparison excluded. No purchase or build release.')
