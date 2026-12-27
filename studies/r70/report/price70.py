# SPDX-License-Identifier: MIT
"""Reconcile three EE70 alternatives and two separate G69 changes. No purchasing authority."""
import csv,sys,math
from pathlib import Path
from collections import Counter
def table(i,n):
    with (Path(sys.argv[i])/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def eq(a,b):
    assert abs(a-float(b))<.00001,(a,b)
e=table(1,'ledger')
for row in table(1,'costs'):
    op=row['option']
    a=[r for r in e if r['arch']==op]
    assert len(a)==len({r['key'] for r in a})==int(row['lines'])
    pending=sum(r['group']=='open' for r in a)
    assert pending==int(row['unknown']) and not int(row['complete'])
    def total(groups=None,side='low',currency='USD'):
        return sum(float(r[side]) for r in a if r['cc']==currency and r['group']!='open' and (not groups or r['group'] in groups))
    for c in ['USD','CNY','EUR']:eq(total(['purchase'],currency=c),row['bought'+c])
    for side,tag in [('low','min'),('high','max')]:
        eq(total(side=side),row['USD'+tag])
        eq(total(['shop','shared machining','PCBA preparation'],side),row['shop_'+tag])
    print(op,len(a),'unique keys',pending,'open. Partial USD',row['USDmin'],row['USDmax'],'plus',row['boughtCNY'],'CNY',row['boughtEUR'],'EUR')
    if op=='B44':base=row
bom=table(2,'BOM')
for name in ['parallel','hollow']:
    b=[r for r in bom if r['option']==name]
    n=sum(r['kind']=='pending' for r in b)
    def one(cc):
        return sum(float(r['unit'])*float(r['one_qty']) for r in b if r['ccy']==cc and r['kind']!='pending')
    for r in table(2,'loadout'):
        if r['architecture']!=name:continue
        kg=sum(float(j['kg_per'])*float(j['one_qty']) for j in b if j['kg_per']!='open')
        eq(kg,r['known_corner'])
        if r['option']!='stock_only':
            kg+=math.pi*100*179*7.85e-6+float(r['analog_wheel'])+float(r['other_proxy'])
        eq(140.04759539+4*(kg-5.21396486),r['total_kg'])
        print(name,r['option'],'subtotal kg',r['total_kg'])
    for r in table(2,'cost'):
        if r['design']!=name:continue
        hi=r['case']=='high'
        assert n==int(r['open_lines']) and r['actual_total']=='open'
        shop=(13 if hi else 5.25)*90
        first=one('USD')+(.75*(176.17+45.09))+shop+(132 if hi else 50)
        batch=4*(one('USD')+shop)+(395 if hi else 130)
        eq(first,r['first_USD'])
        eq(batch,r['four_USD'])
        old=base['USDmax' if hi else 'USDmin']
        eq(float(old),r['old_USD'])
        eq(float(base['boughtCNY']),r['credit_CNY'])
        eq(float(old)-float(r['credit_USD'])+batch,r['conditional_replacement_USD'])
        for cur in ['JPY','EUR']:eq(4*one(cur),r['four_'+cur])
        print(name,r['case'],'first USD %.2f four %.2f wheel substitution %.2f plus %.2f EUR and %.0f JPY'%(first,batch,float(r['conditional_replacement_USD']),4*one('EUR'),4*one('JPY')))
# A whole-metre scenario separate from the published length allocation.
print('Parallel chain, difference if sold by full metre for four only EUR %.4f'%((2-4*.47625)*9.33))

