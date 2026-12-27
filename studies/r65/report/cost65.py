# SPDX-License-Identifier: MIT
"""Whole-stock purchasing sensitivity. No authorization or complete quotation."""
from pathlib import Path
from decimal import Decimal as D
import csv,sys,math
G,E,S,L=map(Path,sys.argv[1:])
def tab(p,n):
 with (p/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def near(x,y):
 assert abs(D(x)-D(y))<D('.01'),(x,y)
def cash(x):return f'{x:.2f}'
def band(x):return ' to '.join(map(cash,x))
g=tab(G,'corner_cost');s=tab(S,'one_corner');b=tab(E,'electrical_BOM')
alloc=tab(Path(__file__).parent,'residual65')
for t,a,c in [(g,'option','line'),(s,'scope','id'),(b,'path','id')]:
 assert len(set((r[a],r[c])for r in t))==len(t)
def bus(k):
 return sum(D(r['extended'])for r in b if r['path']==k)
for r in b:
 if r['extended']!='TBD':near(D(r['reference'])*D(r['qty']),r['extended'])
print('Bus common',cash(bus('shared')),'K additions',cash(bus('K')),'HG additions',cash(bus('HG')),'bus open',sum(r['path']=='open'for r in b))
assert bus('shared')==D('3330.68')
for k in ['HG','K','U','UB']:
 el=bus('shared')+bus('K' if k!='HG' else k)
 old=k in ['HG','K']
 lines=[r for r in g if r['option'] in (k,'common')]if old else[r for r in s if r['scope'] in k and r['currency']!='CNY']
 print('\n',k,'mechanical open rows',sum(r['subtotal_low'if old else'allocated_min']=='TBD'for r in lines))
 totals={}
 for currency in ['USD','GBP','EUR']:
  sel=[r for r in lines if r['currency']==currency and r['subtotal_low' if old else'allocated_min']!='TBD']
  if not sel:continue
  m=[]
  for end in range(2):
   def prices(r):
    if old:
     a=D(r[('subtotal_low','subtotal_high')[end]])
     one=a+D(r['standalone'])-D(r['subtotal_low'])
     four=4*a
     if (k,r['option'],r['line'])==('K','K','A'):
      assert 106*4<864
      four=D(r['stock_unit_cost'])
    else:
     ext=('min','max')[end]
     a=D(r['allocated_'+ext]);q=D(r['qty_each'])
     one,four=(D(math.ceil(n*q))*a/q for n in [1,4])
     near(one,r['first_'+ext]);near(four,r['four_'+ext])
    return a,one,four
   parts=[prices(r)for r in sel]
   a,one,four=map(sum,zip(*parts))
   shop=sum(p[0]for r,p in zip(sel,parts)if r['kind'if old else'basis']in ('allowance','estimate'))
   proxy=sum(p[0]for r,p in zip(sel,parts)if r['kind'if old else'basis']=='proxy')
   if old:
    t=next(r for r in tab(G,'corner_totals')if r['choice']==k and r['currency']==currency)
    ee=next(r for r in tab(E,'compare')if r['path']==k and r['ccy']==currency)
    suffix=('low','high')[end]
    near(a,t['known_'+suffix]);near(one,t['whole_stock_'+suffix])
    near(4*a+(el if currency=='USD'else 0),ee['partial_'+suffix])
    if currency=='USD' and not end:print('allocation outside EE64 named reference/proxy/shop columns',cash(4*(a-shop-proxy)-D(ee['mechanical_ref'])),'extra whole stock',cash(four-4*a))
   elif currency=='USD':
    t=next(r for r in tab(S,'totals')if r['scope']==k and r['type']=='catalog_proxy_allowance')
    near(four,t['four_'+('low','high')[end]])
   m.append((a,shop,proxy,one,four))
  a,shop,proxy,one,four=map(list,zip(*m))
  print(currency,'allocated',band(a),'of which shop/consumables',band(shop),'proxy',band(proxy),'first',band(one),'four',band(four))
  if currency=='USD':
   print('four plus matched bus',band([x+el for x in four]),'bus',cash(el))
   def levels(v):return [v[0],sum(v)/2,v[1]]
   def res(t):return [sum(D(r[i+'_USD'])for r in alloc if k in r['applies'].split() and r['charge']==t)for i in ['low','plan','high']]
   def summary(label,v):print(label,*map(cash,v))
   each=res('each');once=res('once')
   summary('extra per corner',each)
   summary('first with local allowances only',[x+y for x,y in zip(levels(one),each)])
   summary('bus and shared allowances',[el+x for x in once])
   summary('four with local and shared scenarios',[x+4*y+z+el for x,y,z in zip(levels(four),each,once)])
print('\nBearing swap only for HG or K if qualified. Saving USD',cash(8*D('101.59')-D(next(r['extended']for r in b if r['id']=='Tn'))))
print('Loaded as drawn, Nm 4 grip .20 at 12 mm radius gives radial force at outboard bearing, N',round(4/.012*math.hypot(1,5)*(237-200.7)/(251.5-200.7),1))
for r in tab(L,'cost42'):
 match=[z for z in tab(L,'BOM42') if z['scope']!='yaw only' or int(r['powered_adders_included'])]
 usd=D(0)
 for z in match:
  if z['extended']=='TBD':continue
  near(D(z['order_qty'])*D(z['unit_or_lot']),z['extended'])
  if z['currency']=='USD':usd+=D(z['extended'])
 near(usd,r['reference'])
 assert sum(z['extended']=='TBD'for z in match)==int(r['TBD_rows'])
 lots=[z for z in tab(L,'shop42') if z['case']==r['scenario']and(z['scope']=='base'or int(r['powered_adders_included']))]
 near(sum(D(z['hours'])*D(z['rate'])for z in lots),r['labor'])
 near(sum(D(z['allowance'])for z in lots),r['material_allowance'])
 x=sum(D(r[c])for c in ['reference','material_allowance','QBOL_delivery','other_freight_allowance','tax_sensitivity','labor'])
 near(x,r['assembled_USD'])
 if r['scenario']=='planning':print('L42 powered adders',r['powered_adders_included'],'USD',cash(x),'EUR',r['plus_EUR'],'unknown',r['TBD_rows'])
print('No scenario prices a qualified corner. U has no independent backup. Bus compared on EE64 basis only.')
