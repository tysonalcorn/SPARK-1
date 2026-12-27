# SPDX-License-Identifier: MIT
"""Separate cost baskets. Offline arithmetic only. USD unless stated, other currency kept separate."""
from pathlib import Path
import csv,sys
from decimal import Decimal as D
from collections import Counter
S,G,E=map(Path,sys.argv[1:])
def data(d,n):
 with (d/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def pick(t,**kw):
 r,=[r for r in t if all(r[k]==v for k,v in kw.items())];return r
def totals(t,cols):return [sum((D(r[k])for r in t if r[k] not in ('TBD','')),D(0))for k in cols]
def price(t,cols):return [D(t[k])for k in cols]
def add(*t):return [sum(n)for n in zip(*t)]
def f(t):return '..'.join('%.2f'%u for u in t)
b=data(S,'bill');a=data(S,'allocation');c=data(S,'cost')
xc=data(E,'crosswalk');parts=data(E,'parts')
print('S62 allocation roles',sorted(Counter(r['role']for r in a).items()))
print('Currencies separate. One-corner stock includes whole packs. Estimates exclude open safety, fixtures and other lines.')
for plan in ('UK','UR','CK','CR'):
 rows=[r for r in b if r['plan']==plan]
 usd=[r for r in rows if r['currency']=='USD']
 pc=[r for r in usd if r['group']in ('corner','catch')]
 for kind,sub,cols in [('first',pc,['firstL','firstH']),('corners4',pc,['fourL','fourH']),('allocated',usd,['fourL','fourH'])]:
  basket=totals(sub,cols)
  assert [round(z,2) for z in basket]==price(pick(c,plan=plan,scope=kind),['partial_USD_low','partial_USD_high'])
  if kind=='allocated':
   plus=' + EUR3.70'+(' + JPY79920' if plan[0]=='C'else ' with USD family substitution')
   print(plan,kind,f(basket)+plus)
  else:print(plan,kind,f(basket),'+ JPY'+('19980'if kind=='first'else '79920')if plan[0]=='C' else '')
u=[r for r in a if r['role']=='index']
exact=totals([r for r in u if r['ccy']=='USD'],['lo','hi'])
proxy=price(pick(b,plan='UK',id='K_US'),['fourL','fourH'])
assert add(exact,proxy)==price(pick(c,plan='UK',scope='allocated'),['partial_USD_low','partial_USD_high'])
assert totals([r for r in u if r['ccy']=='CNY'],['lo','hi'])==[9116,9116]
print('UK indexed instead of proxy',f(exact),'+ CNY9116 + EUR3.70')
cross=[r for r in xc if r['path']in ('shared','K')]
for r in cross:
 q=pick(b,plan='UK',group='power',id=r['id'])
 assert D(q['fourL'])==D(r['ext'])==D(r['unit'])*D(r['qty'])
power=totals(cross,['ext'])[0];assert power==D('3429.48')
change=D(pick(xc,id='G9KB')['ext'])-D(pick(xc,id='E62_K')['ext'])
logic=D(pick(parts,item='DDR-30L-24')['extended'])
print('13 common power references',power,'conditional change',change,'isolator',logic)
gear=data(G,'corner_cost')
for n in ('1','2','4'):
 rows=[r for r in gear if r['modules']==n]
 for row in rows:
  if row['status']=='open':continue
  for k in ('min','max'):assert D(row['unit_'+k])*D(row['qty'])==D(row['USD_'+k])
 stock=totals([r for r in rows if r['status']=='index'],['USD_min'])[0]
 known=totals(rows,['USD_min','USD_max'])
 assert known==price(pick(data(G,'cost'),modules=n),['add_partial_low','add_partial_high'])
 print('G65 extra stations',n,'indexed',stock,'with machining',f(known),'open categories',sum(r['status']=='open'for r in rows))
# Frozen R66 anchors. S61/system common and print rechecked using S62 bill.
base=totals([r for r in b if r['plan']=='UK'and r['group']in ('common','print')],['fourL','fourH'])
old_station=[D('301.99'),D('526.99')]
# L43 direct includes 67 hired hours at $90 plus stock, material, tax and freight scenario.
head=D('562.09')+D('1725')+D('155')+D('177.74')+67*90
assert head==D('8649.83')
r=pick(data(E,'cost'),model='guard',contacts='G9KB')
p=power+change+logic;assert p==D(r['USD_power_partial'])
main=add(base,[p+head]*2,price(r,['G64_low','G64_high']))
assert add(main,old_station)==price(r,['USD_index_low','USD_index_high'])
t4=pick(data(G,'index'),pack='guard',variant='T4',relay='G9KB')
assert add(main,old_station,known)==price(t4,['known_lower','known_upper'])
print('Frozen EE comparison',f(add(main,old_station)),'G65 T4 additive comparison',f(add(main,old_station,known)))
# Actual T4 replaces four lugs and offboard foot kit. Retain sleeve mount positions.
# G63 receiver bolt split 4 x M8x75 at $0.94 plus 4 x M8x120 at $1.84 in place of 8 x M8x75.
ties=4*(D('.94')+D('1.84'))
assert ties==D('11.12')
print('T4 replacement scope, conditional G9KB, remove receiver stock, labor and separate feet, price ties once',
 f(add(main,known,[ties]*2)),'+ JPY79920 + EUR3.70')
print('G9EA comparison same adjusted scope',f(add(main,known,[ties-change]*2)),'+ JPY79920 + EUR3.70')
print('No total. Neither estimate includes a price for four additional brakes or a qualified service station.')

