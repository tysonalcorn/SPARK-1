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
b=keyed(S,'out/BOM72','lot')
old=keyed(E,'basis/station_lots','lot')
assert len(b)==225 and set(b)==set(old)
assert Counter(t['disposition'] for t in b.values())=={'partial':136,'open':82,'shared check':7}
assert all(v['partial_low']==v['partial_high']=='TBD' for v in b.values() if v['disposition']!='partial')
e=keyed(S,'out/electrical','EE77')
assert set(e)==set(keyed(E,'gates','code'))
assert Counter(x['scope'] for x in e.values())=={'existing cross-reference':15,'boundary unresolved':11,'blocked or separate':7}
assert all((x['lot'] in b)==(x['scope']=='existing cross-reference') and x['increment']=='not priced' for x in e.values())
a=keyed(S,'out/head','L53')
lots=keyed(L,'lots54','lot')
assert len(a)==98 and set(a)==set(lots)
assert all(t['S72']==lots[k]['owner'] and t['S72'] in b for k,t in a.items())
assert D('140.72')==sum(D(t['L53_ext'])for t in a.values()if t['action'].startswith('EE76 raw'))
usd=[x for x in b.values()if x['cc']=='USD']
work=[x for x in usd if x['kind']=='machining']
assert len(work)==15 and len(usd)==133
assert len({x['lot']for x in work}&{'50-shop','C-pair','G75-W5','63-S55'})==4 and b['50-bundle']['kind']=='material'
for k in ['L52-E02','L52-E03','L52-E04']:
    assert b[k]['parent']=='50-shop' and b[k]['kind']=='pool_review'
assert b['63-S66']['disposition']=='open' and b['50-L48-258']['disposition']=='open'
for k,v in keyed(H,'out/labor','line').items():
    if v['decision']=='included once':
        assert b[k]['kind']=='machining'
        for c in ['low','high']:assert D(v[c+'_USD'])==D(b[k]['partial_'+c])
orig=rows(S,'out/budget')
variants=rows(S,'out/replacement')
g79=rows(H,'out/cost')
diff={}
for col in ['low','high']:
    f='partial_'+col
    for r in orig:
        if r['scenario']=='S72':assert sum(D(i[f]) for i in b.values() if i['cc']==r['currency']).quantize(D('.01'))==D(r[col])
    roll=lambda names:sum(D(i[f]) for i in usd if i['kind'] in names)
    total=sum(D(i[f]) for i in usd)
    diff[col]=[total,roll(['machining'])]
    changes={i['lot']:D(i[f])-(D(old[i['lot']][col])if old[i['lot']][col]!='TBD' else D(0))for i in usd}
    assert sum(changes.values())==D('-38.27') and sum(x!=0 for x in changes.values())==8
    assert sum(v for k,v in changes.items() if k.startswith('G75-'))==D('-46.22')
    assert sum(v for k,v in changes.items() if k.startswith('50-'))==D('7.87')
    assert changes['M6-head']==D('0.08')
    for j,x in enumerate(variants):
        alternative=total+D(g79[2]['stock_USD'])-D(g79[1]['stock_USD'])+D(g79[2+j]['shop_'+col+'_USD'])-D(g79[2]['shop_'+col+'_USD'])
        assert D(x['USD_'+col])==alternative.quantize(D('.01')) and D(x['EUR'])==D('61.15') and D(x['CNY'])==9116
    print(col,'USD %.2f incl shop %.2f, material %.2f, stock %.2f'%(total,diff[col][1],roll(['material']),roll(['stock_reference'])))
print('Machining share of spread %.3f%%'%(100*float((diff['high'][1]-diff['low'][1])/(diff['high'][0]-diff['low'][0]))))
print('USD -38.27 = -46.22 lower +7.87 head +0.08 common bolts. 82 open, 7 shared. No duplicate electrical or alternate cost.')
