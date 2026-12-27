# SPDX-License-Identifier: MIT
"""Scope audit of alternative stock, weighted planning cases and service screens."""
import csv,sys,re
from pathlib import Path
from decimal import Decimal as D
from collections import defaultdict
s,e=map(Path,sys.argv[1:])
def read(d,name):
    with (d/(name+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def near(x,y,tol=.00501):
    assert abs(float(x)-float(y))<tol,(x,y)
lots=read(s,'lots')
for k in lots:
    if k['partial']!='TBD':near(D(k['stock_qty'])*D(k['ref_unit']),k['partial'])
z=[r for r in lots if r['scope']=='S58']
assert len({r['id']for r in z})==len(z)
for c in ['USD','EUR']:
    t=[r for r in z if r['currency']==c and r['partial']!='TBD']
    print('S58',c,len(t),'reference rows',sum(D(r['partial'])for r in t))
print('S58 open references',sum(r['partial']=='TBD'for r in z))
q=read(s,'operation')
for k in ['low','high']:
    for r in q:near(float(r[k+'_h_each'])*float(r['count'])*90,r[k+'_USD'])
    print('S58 shop at USD90/h estimate',k,sum(D(r[k+'_USD'])for r in q))
assert 463*2+336*2+4*3<=6*304.8
print('S58 four rail blanks 2x463+2x336, four assumed 3 mm cuts, 6 ft remnant mm',round(6*304.8-2*(463+336)-12,1))
beds=read(s,'plates')
assert len(set(x['name']for x in beds))==len(beds)
t=0
for r in beds:
    edge=min(float(r[k]) for k in ['ext_minX','ext_minY'])
    edge=min(edge,256-max(float(r[k])for k in ['ext_maxX','ext_maxY']))
    near(edge-.35,r['edge_less035'])
    assert float(r['Z'])<256 and edge>.35 and r['result']=='screen'
    t+=sum(int(m)*dict(h=3600,m=60,s=1)[k] for m,k in re.findall(r'(\d+)([hms])',r['estimate']))
print('S58 estimates',len(beds),'grams',sum(D(r['grams'])for r in beds),'seconds',t,'min edge',min(float(r['edge_less035']) for r in beds),'max Z',max(float(r['Z'])for r in beds))
for r in read(s,'lower_groups'):
    assert int(r['count'])==len(r['ids'].split())
assert sum(int(r['count'])for r in read(s,'lower_groups'))==146
print('Lower hardware group kg',round(sum(float(r['kg_R'])for r in read(s,'lower_groups')),6))
B=read(e,'RS_BOM')
M=read(e,'RS_mass')
R=read(e,'RS_cost')
A=read(e,'RS_allowances')
assert len({i['id']for i in B})==len(B)
for x in R:
    selected=[r for r in B if r['variant'] in (x['variant'],'both')and r['group']!='optional' and x['group']in ('scope',r['group'])]
    known=[r for r in selected if r['USD_each']!='TBD']
    assert len(known)==int(x['priced']) and len(selected)-len(known)==int(x['open'])
    if known:near(sum(D(r['units'])*D(r['USD_each']) for r in known),x['USD_reference'])
for r in A:
    value=(float(r['assumed_each_USD'])+float(r['shop_hr_each'])*float(r['assumed_rate']))*float(r['qty'])*float(r['multiplier'])
    near(value,r['modeled_lot'])
for r in read(e,'RS_scenario'):
    ref=next(x['USD_reference']for x in R if x['group']=='scope'and x['variant']==r['option'])
    extra=sum(D(x['modeled_lot'])for x in A if x['variant']==r['option'] and x['scenario']==r['case'])
    near(extra,r['assumed'])
    near(extra+D(ref),r['scenario'])
    print(r['option'],r['case'],'reference, allowance, combined scope USD',ref,extra,r['scenario'])
for r in M:
    total=sum(float(r[k])for k in 'baseline head39 new_rails retire_TEQ retire_TEP5 retire_TEP48 plates clamps K controls'.split())
    near(total,r['subtotal'],1.e-6)
    print('RS',r['variant'],r['host'],'kg',round(total,6))
print('Prices apply to their own branch only. No combined procurement figure.')


ref={k['id']:D(k['partial']) for k in z if k['currency']=='USD'and k['partial']!='TBD'}
direct={k['id']:D(k['USD_line'])for k in B if k['USD_each']!='TBD'}
print('HG100 and controls with bearings, RS03 with bearings, delta after converter reference USD',sum(ref[k]for k in ('M','D','B')),direct['M13']+direct['M16'],direct['M13']+direct['M16']-sum(ref[k]for k in ('M','D','B'))-D('324.76'))
print('Matched G60 subtotal inside EE62 USD',sum(direct[k] for k in ('M0','M1','M3','M4','M5','M13','M14')))
for j in ('bearing block','spindle'):
    qj=next(k for k in q if k['job']==j)
    stock=ref['H']+ref['B']if j=='bearing block'else ref['S']
    print(j,'replacement ceiling USD per corner before offsets',*[round((stock+D(qj[h+'_USD']))/4,4)for h in ('low','high')])
# Timken UCP205. Dimensions in millimeters from the manufacturer, see integration63.md.
lower={k['id']:k for k in read(s,'lower')}
def dim(k,d):
    r=lower[k]
    return float(r[d.upper()])-float(r[d])
for key in ('RF','LF','RB','LB'):
    h=key+'_housing'
    centres=[sum(float(lower[key+'_bearing'+j][d])for d in ('y','Y'))/2 for j in '01']
    assert abs(centres[1]-centres[0])==23
    print(key,'block L,W,H mm',*[dim(h,d) for d in 'xyz'],'UCP205 length excess, paired housing and ring-only width excess mm',round(140-dim(h,'x'),1),round(2*38-dim(h,'y'),1),round(2*34.1-dim(h,'y'),1))
