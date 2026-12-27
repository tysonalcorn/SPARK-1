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
G,H,E=map(Path,sys.argv[1:])
lots=keyed(E,'basis/station_lots','lot')
work=keyed(H,'out/labor','line')
cost=rows(H,'out/cost')
assert len(work)==14
assert lots['63-S66']['cc']=='TBD' and lots['G75-W5']['required']=='32'
for key,mm in [('low',140),('high',280)]:
    total=D(0)
    f=key+'_USD'
    for k,r in work.items():
        if r['decision']=='included once':
            assert D(r[f])==D(lots[k][key])
            total+=D(lots[k][key])
    assert D(cost[2]['shop_'+f])==total
    one=D(work['G75-W5'][f])/32
    extra=D(0)
    for k,cycles in [('M1',1),('M2',2),('M3',1)]:
        labor=one*cycles*int(work[k]['count'])
        assert D(work[k][f])==labor
        extra+=labor
    assert total+extra==D(cost[3]['shop_'+f])
    assert extra*60==mm*90
    print(key,'base USD',total,'conditional incremental USD',extra,'at 90/h equals',mm,'minutes. USD partial',total+D('412.09'),'or',total+extra+D('412.09'))
print('3.5–7 h would require USD 315–630 at that rate. It does not follow from M1 through M3. Keep mixed currencies separate.')

