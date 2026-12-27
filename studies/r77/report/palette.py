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
S,G,H,E,L=map(Path,sys.argv[1:])
a=rows(S,'out/repair')
d=rows(S,'out/dry')
m=keyed(S,'out/material','part')
assigned=Counter()
for r in a:assigned[r['colour']]+=D(r['grams'])
assert len(a)==26 and sum(assigned.values())==D('1992.76')
for r in d:assigned['ivory' if r['part']=='D71_hatch' else 'navy']+=D(r['g'])
assigned['ivory']+=2*D(m['centre']['g'])
assert len(d)==5 and sum(assigned.values())==D('2066.95')
for r in rows(S,'out/palette'):
    if r['items']!='33':continue
    colour=r['colour']
    cs=assigned.keys() if colour=='ALL' else [colour]
    count={k:math.ceil(assigned[k]*D(r['factor'])/1000)for k in cs}
    near(sum(count.values()),r['kg_spools'])
    near(sum(assigned[k] for k in cs),r['grams'])
    near(sum((D('20.99') if k=='ivory' else D('18.99'))*n for k,n in count.items()),r['from_empty_USD'])
    assert r['added_to_BOM']=='0'
for r in rows(S,'out/coupon_cost'):
    parts=r['gauges'].split()
    near(sum(D(m[k]['g'])for k in parts),r['grams'])
    near(sum(int(m[k]['seconds'])for k in parts),r['seconds'])
print('26 panels 1992.76 g. With five guide parts and two centres 2066.95 g. Additional trim samples excluded.')
print('Ivory %.2f g, two spools allow %.4f%% extra, 15%% reserve needs %.3f g above two full spools.'%(assigned['ivory'],100*(2000/float(assigned['ivory'])-1),assigned['ivory']*D('1.15')-2000))
print('Offline three-piece trim estimate 34.29 g, 12488 s. One-piece alternative 28.46 g, 9664 s. No machine qualification.')
