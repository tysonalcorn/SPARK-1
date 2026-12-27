# SPDX-License-Identifier: MIT
"""Match equipment-level prices to the stationary register without mixing currencies or alternatives."""
import csv, sys
from decimal import Decimal as D
from pathlib import Path

station,electrical=map(Path,sys.argv[1:])
def rows(path):
    a=list(csv.DictReader(path.open()))
    assert a and all(r['release']=='0' for r in a)
    return a
s={r['lot']:r for r in rows(station/'BOM76.csv')}
c={r['code']:r for r in rows(electrical/'cost.csv')}
cov={r['id']:r for r in rows(electrical/'coverage.csv')}
assert len(s)==225 and len(c)==115 and cov.keys()==c.keys()
assigned={k:r['station'] for k,r in cov.items() if r['station']}
annotations=[(k,r['lot']) for r in s.values() for k in r['EE76_refs'].split()]
assert len(annotations)==75 and dict(annotations)==assigned
assert len(set(assigned.values()))==71
assert all(r['add_to_station']=='0' for r in cov.values())
links=['J52-B','J52-H','J52-P','J52-S','U52-B','U52-H']
for k in links:
    assert assigned[k]==k and s[k]['cc']==c[k]['currency']=='USD'
    assert s[k]['required']==c[k]['installed']
    assert D(s[k]['low'])==D(s[k]['high'])==D(c[k]['extension'])
assert sum(D(s[k]['low']) for k in links)==D('11.26')
print('115 electrical rows. 75 references hit 71 stationary lots. The other 40 include options, fixtures and unresolved items.')
print('Six lead and housing lots totaling USD 11.26 already included. No credit for terminated or tested assemblies.')
proxies=[k for k,r in s.items() if r['comparison_only_USD']]
assert len(proxies)==4
for lot in proxies:
    row=s[lot]
    alt, = (c[code] for code in row['EE76_refs'].split() if cov[code]['mode']=='material only, new comparison')
    assert row['cc']=='TBD' and alt['currency']=='USD' and D(row['comparison_only_USD'])==D(alt['extension'])
print('Four raw material comparisons excluded, USD',sum(D(s[k]['comparison_only_USD']) for k in proxies))
k=assigned['P01']
assert k==assigned['X01'] and D(c['P01']['extension'])==110 and D(s[k]['low'])==175
print('Pi comparison. USD 110 alternative vs USD 175 baseline, a USD 65 sensitivity for a different memory size. No automatic substitution.')

