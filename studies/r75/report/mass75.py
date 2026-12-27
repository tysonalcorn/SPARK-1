# SPDX-License-Identifier: MIT
"""Map the repeated references back to the vehicle once. No physical mass measurement."""
import csv,sys
from collections import Counter
from pathlib import Path
g,t,s,u,j=map(Path,sys.argv[1:])
def rows(d,n):
    with (d/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def close(x,y,tol=1e-6):assert abs(float(x)-float(y))<=tol,(x,y)
bodies={x['id']:x for x in rows(g,'installed')}
matches=rows(u,'match')
assert len(bodies)==len(matches)==len({x['ordinal'] for x in matches})==len({x['S70'] for x in matches})==374
assert {x['G75']for x in matches}==set(bodies)
for x in matches:
    assert x['S70'].removeprefix('M69_')==x['G75']
    assert 0<=float(x['abs_volume_mm3'])<1e-6 and 0<=float(x['max_bound_delta_mm'])<1e-6
ref={x['id']:x for x in rows(t,'reference')}
assert len(ref)==60 and set(ref)<set(bodies)
for k,x in ref.items():
    close(x['volume'],bodies[k]['mm3'])
    for p,q in zip(x['bounds'].split(),bodies[k]['extents'].split(),strict=True):close(p,q)
delta=rows(g,'delta69')
assert Counter(x['action']for x in delta)==dict(add=30,replace=14,retire=6)
assert all((x['source'] in bodies)==(x['action']!='retire') for x in delta)
assert 2337+30-6-1-11+19==2368
w={x['scope']:float(x['kg']) for x in rows(s,'weights')}
close(sum(float(x['kg_delta'])for x in delta),w['rail'])
earlier={x['state']:float(x['baseline'])for x in rows(g,'ledger69')}
close(w['vehicle'],earlier['open'])
print('374 wheel IDs in the match register. 60 G75 priced shapes within this set. No repeat mass.')
print('Host count from reported changes: 2337 + 24 - 1 - 11 + 19 = 2368. No host reimport.')
ids=rows(j,'head_scope')
assert len(ids)==16 and sum(int(x['retained'])for x in ids)==11
assert all(float(x['bbox_delta'])==float(x['abs_mm3'])==0 for x in ids if int(x['retained']))
b=rows(s,'D70_bill')
bolts=[x for x in b if x['basis']=='stock reference']
assert [int(x['quantity'])for x in bolts]==[4,2,6]
material=0
for x in rows(s,'print'):
    mass=float(x['mm3'])*.00127
    close(x['solid_g'],mass)
    close(x['scenario_USD'],mass*.001*22*1.2)
    close(next(a['solid_mass_g'] for a in b if a['id']==x['name']),mass)
    material+=mass
grams=sum(float(x['solid_mass_g'])for x in bolts)
usd=sum(float(x['quantity'])*float(x['unit_USD'])for x in bolts)
kit=(material+grams)/1000
close(w['D70 hardware and print'],kit)
close(usd,2.6)
print(f'D70 fasteners {grams:.4f} g and four PETG volumes {material:.4f} g, USD {usd+material*.001*22*1.2:.2f} total before open leads and retention.')
core=w['vehicle']+w['head']+w['rail']+kit
gross=core+w['EE74 gross']
for name,x,basis in zip(['allocated','uncredited','growth'],rows(j,'mass'),[core+w['tab cut'],gross,gross+earlier['case']-earlier['open']],strict=True):
    close(w[name],basis)
    close(x['S70_kg'],basis)
    guide=float(x['keeper_mm3'])*float(x['assumed_density'])/1e6
    close(guide*1000,x['net_g'])
    close(basis+guide,x['with_keys_kg'])
    print(f'{name} S70 {basis:.4f} kg, with EE75 guides only {basis+guide:.4f} kg')
print('Upper values may double-count allowances. The three rows are alternatives. No payload, offboard support or completion credit.')
