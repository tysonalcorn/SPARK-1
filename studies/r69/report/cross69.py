# SPDX-License-Identifier: MIT
"""Separate wheel, head and bus alternatives. Digital comparison only."""
from pathlib import Path
import csv,sys
from decimal import Decimal as D
G,Q,S,L=map(Path,sys.argv[1:])
def read(d,k):
    with (d/(k+'.csv')).open()as f:r=list(csv.DictReader(f))
    assert all(x['release']=='0'for x in r)
    return r
def total(r,k):return sum(D(x[k])for x in r if x[k]not in ('TBD','open'))
def cash(x):return D(x).quantize(D('.01'))
def same(x,y):assert abs(D(x)-D(y))<D('.00001'),(x,y)
# Normalize head-only priced scope. Express the labour and materials before freight or tax.
bom=read(L,'BOM46');shop=read(L,'shop46')
groups={'support','rails','yaw','head','audio'}
use=[r for r in bom if r['group']in groups]
assert len(use)==len({r['lot']for r in use}) and sum(r['extended']=='TBD'or r['currency']!='USD'for r in use)==45
refs=total([t for t in use if t['currency']=='USD'],'extended')
same(refs,'1076.2629')
ledger=read(Q,'ledger');cost=read(Q,'cost')
n=[r for r in read(Q,'delta')if r['key']=='D1']
assert len(n)==1 and 'S270'in n[0]['note']
for k,m in [('low','lean'),('high','planning')]:
    paid=[r for r in shop if r['mode']==m and r['group']in groups]
    assert all(D(r['rate'])*D(r['hours'])==D(r['labor'])for r in paid)
    rate=D(90);fixed=total(paid,'allowance')+(15 if m=='planning' else 0)
    sub=refs+fixed+rate*total(paid,'hours')
    l=next(r for r in read(L,'cost46')if r['option']=='moving'and r['case']==m)
    same(l['material'],total(paid,'allowance'))
    same(l['paid_h'],total(paid,'hours'))
    same(l['owner_h'],total(paid,'owner_hours'))
    same(l['partial_assembled'],cash(refs+fixed+total(paid,'labor')+D(l['freight'])+D(l['tax'])))
    print('L46',k,'moving head alone, $90/h normalized ex freight/tax',cash(sub),'USD. Ledger scenario incl selected extra costs',l['partial_assembled'])
    for a in ['B44','C44']:
        t=[r for r in ledger if r['arch']==a]
        assert len(t)==len(set(r['key']for r in t))
        gross=total([r for r in t if r['cc']=='USD'],k)
        nominal=next(r for r in cost if r['arch']==a and r['category'].startswith('partial USD'))
        same(gross,nominal[k])
        assert sum(r[k]in ('TBD','open')for r in t)==int(nominal['lines'])
        head=[r for r in t if r['key'].split('/')[0]in ('L44','BOM44','shop44','head process','head labor')and r['cc']=='USD']
        retire=total(head,k)
        same(retire, '4836.2229'if k=='low'else '9176.2229')
        assert sum('MPQ'in r['item']for r in t)==1+(a=='C44')
        assert {r['key'].split('/')[-1]:D(r[k]) for r in t if r['key'].endswith(('E-G-S','E-G-E'))}=={'E-G-S':D(859),'E-G-E':D(799)}
        if a=='C44':
            prior=next(D(r['partial_USD'])for r in read(G,'cost')if r['scenario']==k)
            same(gross-prior,'96.73')
        yuan=total([r for r in t if r['cc']=='CNY'],k)
        assert yuan==(9116 if a=='B44' else 0)
        print(a,k,'partial USD',cash(gross),'+ CNY',yuan,'unresolved',nominal['lines'],'replace L44 once with L46 at matched rate, USD',cash(gross-retire+sub),'+ CNY',yuan)
# Conditional head substitutions from S64. No EE69 board mass or cage cost is inferred.
mass=read(L,'mass46')
for h in ('S63P','G67'):
    base=next(r for r in read(S,'config') if r['platform'].replace('-','')==h and r['head']=='L44-high')
    trial=next(r for r in mass if r['host']==h and r['study']=='high')
    rise=D(trial['head'])-D('7.387933859352429')-D('.753678244')-D('1.74')
    same(D(base['planning_kg'])+rise,trial['trial'])
    same(D(base['if_no_relay_credit'])+rise,trial['noRelay'])
    print(h,'conditional L46 high',round(D(trial['trial']),3),'kg without ancillary redesign')
for r in read(L,'EE69compare46'):
    z=next(q for q in read(Q,'dispatch') if q['pack']=='B30'and q['trip']==r['route']and q['condition']==r['env']and q['case']==r['host'])
    add=D(z['minutes'])/60*D(r['watts'])
    demand=D(z['UWh'])+add
    same(D(z['cap'])-D('1.05')*demand,r['U5'])
    same(D(z['cap'])-D('1.05')*D(z['DWh']),r['D5'])
    if r['route']=='mixed3'and r['env']=='mild'and r['host']=='budget':
        print('Extra W',round(D(r['watts']),2),'upper remaining Wh at 105% demand',cash(r['U5']),'and alternative 95% capacity',cash(D(z['cap'])*D('.95')-demand))

