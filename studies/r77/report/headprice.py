# SPDX-License-Identifier: MIT
"""Offline comparison, millimetres unless stated. Assertions required."""
import sys, csv, math, hashlib
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as D
if not __debug__: raise RuntimeError('Use Python with assertions enabled')
def rows(root,name):
    with (root/(name+'.csv')).open(encoding="utf-8") as f:
        data=list(csv.DictReader(f))
    assert data and all(r.get('release','0')=='0' for r in data)
    return data
def keyed(root,name,key='id'):
    a=rows(root,name)
    t={r[key]:r for r in a}
    assert len(t)==len(a)
    return t
def near(x,y,tol=1e-6):
    assert abs(float(x)-float(y))<tol,(x,y)
L,E=map(Path,sys.argv[1:])
lot=keyed(L,'lots54','lot')
groups=keyed(L,'groups54','pool')
base=keyed(E,'basis/station_lots','lot')
elec=keyed(E,'tables/units','purchase')
assert len(lot)==98 and len(set(x['owner'] for x in lot.values()))==95 and len(groups)==92
split=defaultdict(D)
for k,r in groups.items():
    members={n for n,q in lot.items()if q['pool']==k}
    assert members==set(r['lots'].split())
    booked,=[lot[n] for n in members if lot[n]['book_once']=='1']
    assert booked['charged']==r['subtotal']
    if r['scope']=='S71-B historical':
        assert base[k]['cc']==r['cc']
        near(base[k]['low'],r['subtotal'])
    if r['scope']=='EE76 scenario':
        price=elec['BOM/'+booked['EE76']]
        assert price['S71_lot']==k
        near(price['reference'],r['subtotal'])
    if r['cc']!='TBD':split[(r['scope'],r['cc'])]+=D(r['subtotal'])
assert split[('S71-B historical','USD')]==D('448.1429')
assert split[('EE76 scenario','USD')]==D('140.72')
assert split[('L53 scenario','USD')]==D('7.81')
assert Counter(x['scope']for x in groups.values())=={'S71-B historical':53,'unpriced':31,'shared allowance':3,'EE76 scenario':3,'L53 scenario':2}
usd=sum(n for (mode,cc),n in split.items() if cc=='USD')
print('98 rows → 95 owner IDs → 92 groups including 31 open, 3 shared. USD',usd,'includes USD 140.72 electrical and USD 448.1429 historical. GBP 15.12 and AUD 7.16 separate.')
wire=keyed(E,'tables/units','purchase')['BOM/W76a']
length=5*(670+550)
assert length==6100 and D(wire['reference'])==D('91.67')
for row in rows(L,'compare54'):
    assert row['accepted']=='0'
    if row['ref']!='WW':continue
    rest=D('304.8')*D(row['units'])-length
    assert rest==D(row['spare_mm'])
    landed_limit=D(wire['reference'])-D(row['units'])*D(row['per_order_unit'])
    assert usd-landed_limit==D(row['partial_if_alone'])
    print(row['units'],'ft, spare mm',rest,'conditional reference change USD -'+str(landed_limit)+'. No credit in station.')
print('20 ft would be 4 mm short. Qualification, test tails, regional availability and freight unresolved.')

