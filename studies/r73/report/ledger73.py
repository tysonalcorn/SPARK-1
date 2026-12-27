# SPDX-License-Identifier: MIT
"""Bridge the selected research ledgers. No purchase or release authority."""
from pathlib import Path
from hashlib import sha256
import sys,csv
T,L,G,S=map(Path,sys.argv[1:])
def data(folder,name):
    with (folder/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def add(rows,field):return sum(float(r[field]) for r in rows)
def same(a,b):
    assert abs(float(a)-float(b))<0.000001,(a,b)
for table in ['load','energy']:
    digest=sha256((T/(table+'.csv')).read_bytes()).hexdigest()
    assert {r['source_sha'] for r in data(L,'ee73'+table)}=={digest}
g={r['config']:r for r in data(G,'price_mass')}
costs=[r for r in data(T,'cost') if r['cc']=='USD']
changes=[r for r in data(T,'changes') if r['scope']=='study']
for r in costs:
    selected=[a for a in changes if a['kind']==r['kind']]
    same(len(selected),r['detailN'])
    for side in ['L','H']:
        same(add(selected,'USD'+side),r['extra'+side])
        same(float(r['base'+side])+add(selected,'USD'+side),r['combined'+side])
for side,label in [('L','low'),('H','high')]:
    base=add(costs,'base'+side)
    same(base,g['B44']['project_USD_'+label])
    same(base+add([r for r in changes if r['code'] in ['J','Jop']],'USD'+side),g['joined6']['project_USD_'+label])
purchase=[r for r in changes if r['kind']=='purchase']
for r in purchase:same(float(r['qty'])*float(r['unitUSD']),r['USDL'])
pair=add([r for r in purchase if r['code'] in ['D1','D2']],'USDL')
incr=add(purchase,'USDL')
print(f'Purchase additions USD {incr:.2f}, including D1+D2 {pair:.2f} ({100*pair/incr:.2f}%).')
sup=data(T,'supplies')
assert len({r['replaces'] for r in sup})==len(sup)==5
for r in sup:same((float(r['USD'])-float(r['oldUSD']))*int(r['qty']),r['increment'])
for r in data(T,'totals'):
    option=add(sup,'increment') if 'TEQ' in r['set_'] else 0
    same(r['boughtUSD'],add([a for a in costs if a['kind']=='purchase'],'combinedL')+option)
    same(r['CNY'],g['joined6']['project_CNY'])
    for side,label in [('L','low'),('H','high')]:
        same(add(costs,'combined'+side)+option,r['partial_'+label+'_USD'])
    print(f"{r['set_']} USD purchases {float(r['boughtUSD']):.2f}, partial {float(r['partial_low_USD']):.2f} to {float(r['partial_high_USD']):.2f}, plus CNY {float(r['CNY']):.0f} in each.")
m={r['item']:float(r['kg']) for r in data(T,'burden')}
same(g['joined6']['delta_kg'],m['G72 joined6'])
same(m['G66B'],g['B44']['trial'])
tip=add([r for r in data(S/'out','tool_mass') if r['variant']=='B'],'g')
cuff=add(data(S/'cuff/out','parts'),'solid_g')
same((tip+cuff)/1000,m['S68 tool'])
same(sum(list(m.values())[:9]),m['EE73 B reference'])
wired=m['EE73 B reference']+m['L49']
same(wired,data(L,'ee73load')[0]['kg'])
print(f"Gross cuff + B {cuff+tip:.3f} g. EE73 B {m['EE73 B reference']:.6f} kg. L49 substitution {wired:.6f} kg.")
for row in data(L,'mass50'):
    variant=row['mode']
    delta=add([r for r in data(L,'delta50') if r['mode']==variant],'kg')
    same(row['change'],delta)
    same(float(row['L49'])+delta,row['head'])
    same(wired+delta,row['EE73if_same_baseline'])
    print(f"{variant} including allowance {row['allowance']} kg once, conditional gross {wired+delta+float(row['allowance']):.6f} kg.")
for row in data(L,'cost50'):
    mode=row['variant']
    if mode=='L49':continue
    items=[r for r in data(L,'BOM50') if r['mode']==mode]
    operations=[r for r in data(L,'shop50') if r['variant']==mode and r['mode']==row['scenario']]
    priced=[r for r in items if r['extended']!='TBD']
    assert len({r['lot'] for r in items})==len(items)==int(row['rows'])
    same(len(items)-len(priced),row['unpriced'])
    for r in priced:same(float(r['orders'])*float(r['unit_or_pack']),r['extended'])
    for currency in ['USD','EUR','GBP']:same(add([r for r in priced if r['currency']==currency],'extended'),row[currency])
    for r in operations:same(float(r['hours'])*float(r['rate']),r['labor'])
    for key,col in [('hours','hours'),('owner_hours','owner'),('labor','labor'),('allowance','pool')]:same(add(operations,key),row[col])
    scenario=sum(float(row[k]) for k in ['USD','pool','labor'])
    print(f"{mode} {row['scenario']} standalone USD {scenario:.2f}, GBP {float(row['GBP']):.2f}, {row['owner']} owner hours. Unpriced {row['unpriced']}/{len(items)}.")
print('No L50 cost increment established against the L44 vehicle ledger. Unresolved scopes may overlap.')
