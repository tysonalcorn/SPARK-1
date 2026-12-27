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
ends=keyed(E,'tables/index','net_label')
desk=keyed(E,'basis/desk_markers','tag')
links=rows(E,'tables/end_index')
groups=defaultdict(dict)
for k,p in ends.items():
    assert k=='NET/'+p['original']+'-'+p['end'] and p['state']=='physical open'
    groups[p['original']][p['end']]=p
    if k[4:] in desk:
        r=desk[k[4:]]
        assert (r['card'],r['number'],r['point'])==(p['desk_card'],p['desk_no'],p['terminal'])
        near(r['length_mm'],p['prior_mm'])
assert len(groups)==73 and len(ends)==146
assert {r['original']for r in ends.values() if r['conflicting_code']}=={'P01','P02','P03'}
assert all(set(pair)=={'A','B'} and pair['A']['prior_mm']==pair['B']['prior_mm'] for pair in groups.values())
assert sum(pair['A']['prior_mm']=='TBD'for pair in groups.values())==35
assert {r['original']for r in ends.values() if r['kind']=='group only'}=={'H2','S1','J52'}
assert {r['original'] for r in ends.values() if r['kind']=='vacant'}=={'J51.3'}
assert len(desk)==len(links)==48 and {'NET/'+i for i in desk}=={k for k,r in ends.items()if r['kind']=='wire witness'}
assert len(set((x['card'],x['number'])for x in desk.values()))==48
assert Counter(i['logical'] for i in links)==Counter({'P05':20,**{'J51.'+n:4 for n in '1245678'}})
print('73 logical groups → 146 open ends. 35 unspecified lengths include one vacant cavity and three group-only tags.')
print('Desk 48: subset. Joint 48: refinements for 8 of the 73. NET/P01–03 are distinct from BOM/P01–03.')

