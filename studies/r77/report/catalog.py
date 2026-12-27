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
E=Path(sys.argv[1])
lots=keyed(E,'basis/station_lots','lot')
mapped=keyed(E,'basis/BOM7671','lot')
assert len(lots)==225 and lots.keys()==mapped.keys()
for k,w in lots.items():assert all(v==mapped[k][u] for u,v in w.items() if u!='release')
totals=defaultdict(lambda:[D(0),D(0)])
for w in lots.values():
    if w['cc']=='TBD':continue
    for j,f in enumerate(['low','high']):totals[w['cc']][j]+=D(w[f])
assert sum(w['cc']=='TBD' for w in lots.values())==91
for cc,a,b in [('USD',16540.14,23503.70),('GBP',15.12,15.12),('AUD',7.16,7.16),('CNY',9116,9116)]:
    low,high=totals[cc]
    near(low,a,.0051);near(high,b,.0051)
    print('S71-B reference',cc,'%.2f–%.2f'%(low,high))
u=keyed(E,'tables/units','purchase')
assert len(u)==115 and all(x['add_to_S71']=='0' for x in u.values())
direct=[r for r in u.values() if r['relationship'].startswith('already represented')]
assert len(direct)==48
for p in direct:
    ref=lots[p['S71_lot']]
    assert ref['cc']==p['cc']
    near(ref['low'],p['reference'])
    near(ref['required'],p['installed'])
for k in ('Pico4864','Pololu3415'):
    parts=[x for x in u.values() if x['S71_lot']==k]
    assert len(parts)==2 and sum(D(x['reference']) for x in parts)==D(lots[k]['low'])
    assert sum(D(x['installed'])for x in parts)==D(lots[k]['required'])
    print(k,'two lines pooled to one lot worth USD',lots[k]['low'])
gaps=keyed(E,'tables/readiness')
assert set(gaps)=={k[4:]for k,r in u.items() if r['needs_price']=='1'}
assert len(gaps)==33 and sum(r['S71_link'] in lots for r in gaps.values())==15
assert all(p['complete_price']=='open' and p['missing_for_release'] and p['party'] for p in gaps.values())
print('91 unpriced currency cells are not 91 independent orders. 33 electrical gaps include 15 links and 18 unassigned. No S71-B increment.')

