# SPDX-License-Identifier: MIT
"""Alternative baskets. No currency conversion, sourcing authority or purchasing logic."""
from pathlib import Path
from decimal import Decimal as D
import csv,sys,collections
E,H,G=map(Path,sys.argv[1:])
def read(folder,name):
 with (folder/(name+'.csv')).open()as f:return list(csv.DictReader(f))
def near(a,b,t='0.005'):assert abs(D(str(a))-D(str(b)))<=D(t),(a,b)
def val(row,k):return D(row[k])
def total(rows,k,fx='USD'):
 return sum((val(r,k) for r in rows if r['currency']==fx and r[k]not in ['open','TBD','']),D(0))
def keep(a,*groups):return [r for r in a if r['group']in groups]
def price(a):return str(D(a).quantize(D('0.01')))
def idx(rows,k):
 d={r[k]:r for r in rows};assert len(d)==len(rows);return d
b=read(E,'build')
br=idx(read(E,'bridge'),'side');m=idx(b,'id')
repl=read(G,'coordinated')
gcost=idx(read(G,'cost'),'scenario')
gc=idx(read(G,'corner_cost'),'id')
assert sum(r['low']=='open' for r in b)==89 and sum(r['low']=='open'for r in repl)==85
# Require every original common line once, remove the entire CR drive and catch, install one replacement lot.
common=[r for r in b if r['group']not in ('corner','catch')]
assert idx(common,'id')==idx([r for r in repl if r['origin']!='G66'],'id')
add=idx([r for r in repl if r['origin']=='G66'],'id')
assert set(add)=={'G66-'+code for code in gc}
assert (len(b),len(repl),len(gc))==(244,232,28)
assert D(gc['K']['four_low'])==4*D(gc['K']['first_low'])==9116
assert all(m[n]['currency']=='USD' for n in ('E-G-S','E-G-E','E-G-W','SENS-02'))
assert sum(val(m[n],'low')for n in ('E-G-S','E-G-E','E-G-W'))==2197
assert val(m['SENS-02'],'low')==D('71.92')*2
assert all(r['item']!='E62_K' and not r['id'].startswith('L43')for r in b)
assert sum(r['id']in ('R4','I21')for r in b)==2
assert sum(r['item']=='E62_B30' and D(r['installed'])==2 for r in b)==1
hb=idx(keep(b,'L44'),'id')
orig=idx(keep(read(E.parent,'BOM44'),'support','rails','yaw','head','audio'),'lot')
assert set(hb)==set(orig)
for k,r in orig.items():
 q=hb[k];assert r['item']==q['item'] and r['installed']==q['installed']
 if q['low']!='open':
  near(val(r,'orders')*val(r,'unit_or_pack'),q['low'],'0.0001')
  near(q['high'],q['low'])
assert total(hb.values(),'low')==D('701.2229')
print('EE67 244 rows, 89 open. G66 232 rows, 85 open. Common lines',len(common),'new G66 rows',len(gc),'open station rows',sum(r['category']=='open'for r in gc.values()))
print('L44 unique lots',len(hb),'open',sum(r['low']=='open' for r in hb.values()),'component subtotal USD',price(total(hb.values(),'low')))
hist={'UK':[(14158+240+880+96+36000+2000+752+15438+36000+9000+1200),(14158+240+880+96+90000+6000+752+15438+72000+18000+2500)]} # S62 index cents
out={}
for i,k in enumerate(('low','high')):
 key='four_'+k
 for id0,s in gc.items():
  q=add['G66-'+id0]
  if q[k]=='open':assert s[key]=='TBD'
  else:near(q[k],s[key])
 for cnt in ('first_','four_'):
  near(total([gc[n]for n in ('ear','bar','min')],cnt+k),90)
 # Independent labor time and material extension.
 paid=[x for x in read(E.parent,'shop44')if x['mode']==('lean','planning')[i]]
 hrs=sum(val(r,'hours')for r in paid)
 assert hrs==(38,75)[i] and sum(val(r,'owner_hours')for r in paid)==19
 mat=sum(val(r,'allowance')for r in paid)
 near(mat,total(keep(b,'head process'),k));near(hrs*90,total(keep(b,'head labor'),k))
 head=mat+hrs*90+D('701.2229')
 stocked,allow,process=[total([r for r in b if r['category']in kinds],k)for kinds in [('component','stock'),('print lot','material allowance'),('process allowance',)]]
 whole=stocked+allow+process
 near(whole,total(b,k));near(whole,br[k]['revised_USD'])
 near(total(b,k,'JPY'),79920)
 power=total(keep(b,'power'),k);payload=total(keep(b,'payload'),k);mech=total(keep(b,'corner','catch'),k)
 assert power==D('2990.72') and payload==D('3186.79')
 base=total(keep(b,'common','print'),k)
 assert base+head+power+payload+mech==whole
 for wheel,C in [('CR',mech),('UK',D(hist['UK'][i])/100)]:
  lower=base+C
  variants=[(D('3429.48'),D('3913.71')),(power+payload,D('3913.71')),(power+payload,D('3745.45')),(power+payload,head),(power+payload,D(('3781.22','9519.25')[i]))]
  out[k,wheel]=lower+power+payload+head
  a=[r for r in read(H,'comparisons')if r['side']==k and r['wheel']==wheel]
  assert len(a)==5
  for j,(r,(elec,neck))in enumerate(zip(a,variants)):
   near(r['head_USD'],neck);near(r['partial_USD'],lower+elec+neck)
   assert (int(r['CNY']),int(r['JPY']),D(r['EUR']))==(9116 if wheel=='UK'else 0,79920 if wheel=='CR'else 0,D('3.70')if j<3 else D(0))
 first=total(gc.values(),'first_'+k);four=total(gc.values(),key)
 near(first,gcost[k]['G66_first']);near(four,gcost[k]['G66_new_x4'])
 out[k,'B']=total(common,k)+four
 near(out[k,'B'],total(repl,k));near(out[k,'B'],gcost[k]['G66_partial_USD'])
 assert total(repl,k,'CNY')==9116 and not total(repl,k,'JPY')
 print(k,'CR stock, materials+print, shop',*(price(t)for t in (stocked,allow,process)),'shop equivalent h',round(process/90,2),'head paid h',hrs,'L44 delta ex freight/tax',price(head-D('3745.45')),'retires EUR3.70')
 print(k,'G66 first / batch USD',price(first),price(four),'plus CNY2279/9116; USD batch saving vs four first articles',price(4*first-four),'vs prior UK',price(out[k,'UK']-out[k,'B']))
 for wheel in ('CR','UK','B'):
  old=out[k,wheel]
  print(k,wheel,'historical USD',price(old),'joint size sensitivity USD',price(old-2197+859+799+669),'plus',('JPY79920'if wheel=='CR'else'CNY9116'))
print('No growth or tax assumptions combined. Unpriced items stay open. Do not add any two whole cases.')
