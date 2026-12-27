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
a=keyed(L,'census54')
screw=keyed(L,'screws54')
assert len(a)==644 and Counter(x['set'] for x in a.values())=={'upper':577,'sound':67}
assert len(screw)==122 and screw.keys()=={k for k,x in a.items()if x['kind']=='screw'}
assert sum(r['optical']=='1' for r in a.values())==228
assert sum(a[k]['optical']=='1' for k in screw)==26 and sum(a[k]['set']=='sound' for k in screw)==7
assert sum(not r['linked_lot'] for r in screw.values())==104
assert len({v['station']for v in a.values()})==644
print('644 records including 228 optics. 122 screw occurrences, 104 without direct pack or kit links.')
path=rows(L,'access54')
assert len(path)==140
blocked=keyed(L,'byjoint54')
for scope,target,expected in [('upper','upper_blocked',34),('host','installed_blocked',16)]:
    hits=defaultdict(set)
    for p in path:
        if p[scope]=='True':hits[p['id']].add(p['test'])
    for k,r in blocked.items():
        assert hits[k]==set(r[target].split())-{'clear'}
    assert len(blocked)==35 and sum(not hits[k] for k in blocked)==expected
    print(scope,expected,'of 35 joints pass all 4 sampled checks. Installed counts come from recorded comparisons.')
assert [k for k in blocked if blocked[k]['upper_blocked']!='clear']==['H12_M3_7_1']
print('Separate upper still fails on H12_M3_7_1. Preserve independent capture and hold closure.')

