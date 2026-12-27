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
ledger=keyed(G,'out/ledger','S71_lot')
picks=keyed(H,'out/picks')
price=keyed(H,'out/shopping','line')
assert len(picks)==244 and len(price)==21
sumcc=defaultdict(D)
for k,r in price.items():
    mult=int(r['sale_qty'])
    assert mult==math.ceil(int(r['units_used'])/int(r['units_per_sale']))
    assert mult*int(r['units_per_sale'])-int(r['units_used'])==int(r['unused_whole_units'])
    assert len([p for p in picks.values()if p['line']==k])==int(r['occurrences'])
    value=D(r['unit_per_sale'])*mult
    assert value==D(r['extended'])
    sumcc[r['currency']]+=value
assert sumcc=={'USD':D('412.09'),'EUR':D('61.15'),'CNY':D('9116')}
wheels=[k for k,r in picks.items() if r['line']=='G75-K']
assert {k.split('_')[0] for k in wheels}=={'LF','LB','RF','RB'} and len(wheels)==8
print('244 assignments on 21 lines. Eight wheel shapes represent four packages.',sorted((a,str(b))for a,b in sumcc.items()))
for k,p in ledger.items():
    assert p['cc']=='USD' or k=='G75-K'
    if p['S71_ext']!='TBD':
        assert D(lots[k]['low'])==D(lots[k]['high'])==D(p['S71_ext'])
prior=sum(D(p['S71_ext']) for p in ledger.values() if p['cc']=='USD' and p['S71_ext']!='TBD')
assert prior==D('424.94') and sumcc['USD']-prior==D('-12.85')
bridge=defaultdict(D)
for r in rows(H,'out/bridge'):
    bridge[r['currency']]+=D(r['delta'])
    assert all(bridge[k]==D(r['running_'+k])for k in sumcc)
assert bridge==sumcc
tube=D(ledger['G75-14952']['S71_ext'])-D(price['G75-14952']['extended'])
head=(D(price['G75-6550']['unit_per_sale'])*4-D(lots['M6-head']['low']))
assert tube==D('40.76') and head==D('0.08')
print('Old basket USD',prior,'excluding open items. Difference USD -12.85 plus EUR 61.15. Tube-only threshold USD',tube,'. Four non-basket head bolts USD +0.08 if repriced.')

