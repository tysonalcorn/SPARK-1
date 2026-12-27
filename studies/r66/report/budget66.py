# SPDX-License-Identifier: MIT
"""Compare like-for-like partial baskets. No currency conversion, orders or landed price."""
import csv,sys
from decimal import Decimal as D
from pathlib import Path
G,E,S=map(Path,sys.argv[1:])
def rows(p,name):
 with open(p/(name+'.csv')) as f:return list(csv.DictReader(f))
def total(items,col):
 return sum(D(r[col])for r in items if r[col] not in ('TBD',''))
m=rows(G,'BOM_delta');a=rows(S,'one_corner');v=rows(S,'system')
p=rows(E,'incremental');u=rows(E,'costs')
def line(o,k):return next(r for r in u if r['option']==o and r['scope']==k)
for r in p:
 if r['ext']!='TBD':
  assert abs(D(r['ext'])-D(r['qty'])*D(r['unit']))<D('.01')
shared=total([r for r in p if r['path']in ('shared','K')],'ext')
assert shared==D('3429.48')
assert {r['id']:D(r['ext']) for r in p if r['path']in ('shared','K') and r['ext']!='TBD'}=={r['line']:D(r['USD_low'])for r in v if r['group']=='power'and r['USD_low']!='TBD'}
print('single shared rail subtotal incl two packs and RB',shared)
print('Domestic Kinco CNY if priced instead of USD proxy',total([r for r in m if r['id']=='K'],'low'))
print('S61-C brakes JPY once per corner / four',*(total([r for r in a if r['ccy']=='JPY'],k+'_low')for k in ('first','four')))
for tier in ('low','high'):
 col='USD_'+tier
 def base(group):return total([r for r in v if r['group']==group],col)
 def group(name):return total([r for r in m if r['scope']==name and r['ccy']=='USD'],tier)
 items=[r for r in a if r['ccy']=='USD']
 first=total(items,'first_'+tier).quantize(D('.01'))
 four=total(items,'four_'+tier)
 nonshop=total([r for r in items if r['type']!='allowance'],'four_'+tier)
 assert four==base('wheel') and base('power')==shared
 hardware=base('common')+base('print')
 foot=group('stationary only')
 C=four+hardware+shared+base('station')-foot
 K=group('wheel')+hardware+shared+group('receiver')
 assert K==D(line('pair150_G9EA','G63')[tier])
 assert K+D(line('L42','planning')[tier])==D(line('pair150_G9EA','G63 incl L42 planning overlay')[tier])
 assert D('51.88')==foot and group('receiver')==base('station')-foot+D('3.60')
 print(tier,'stationary feet excluded',foot,'common frame and print',hardware)
 print('G63 four project modules, receiver, pre-head',group('wheel'),group('receiver'),K)
 print('S61-C first USD, four catalog/proxy stock, planning allowances, four partial, receiver, pre-head, delta vs G63',first,nonshop,four-nonshop,four,base('station')-foot,C,C-K)
 print('S61-C working L42 parked comparator with feet',C+foot+D('3913.71'))
 print('G63 working L42 parked comparator with feet',K+foot+D('3913.71'))
 print('G63 with conditional relay delta only',D(line('pair150_G9KB','G63')[tier]),'delta',D(line('pair150_G9KB','G63')[tier])-K)
assert total([r for r in a if r['line']=='6004'],'four_low')==D('39.99')
print('open rows, never zero G63 wheel and receivers / C corner / C system / EE65 all options',
 sum(r['low']=='TBD'for r in m if r['scope']in ('wheel','receiver')),sum(r['four_low']=='TBD'for r in a),
 sum(r['USD_low']=='TBD'for r in v),sum(r['ext']=='TBD'for r in p))

