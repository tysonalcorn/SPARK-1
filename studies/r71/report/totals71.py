# SPDX-License-Identifier: MIT
"""Partial scope checks, amounts in their listed currency. Not a procurement estimate."""
from pathlib import Path
import csv,sys
from decimal import Decimal as D
q=Path(sys.argv[1])
def rows(tag):
    with (q/(tag+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
for profile in rows('budget'):
    variant=profile['case']
    lines=[r for r in rows('ledger') if r['arch']=='B44' or (variant!='B44' and r['arch'] in ('both',variant) and (variant!='T51' or r['key']!='A/4'))]
    assert len(lines)==int(profile['rows'])
    gaps=[r for r in lines if r['group']=='open']
    assert len(gaps)==int(profile['open'])
    def total(curr,side='low',groups=()):
        return sum(D(r[side]) for r in lines if r['cc']==curr and r['group']!='open' and (not groups or r['group']in groups))
    buy=total('USD',groups=['purchase'])
    lo,hi=[total('USD',j)for j in ('low','high')]
    cny=total('CNY')
    assert (buy,cny,lo,hi)==tuple(D(profile[k]) for k in ('bought','CNY','USD_partial','USD_partial_high'))
    print('%s USD %.2f purchase references, %.2f to %.2f partial incl purchases, plus CNY %d. Open %d'%(variant,buy,lo,hi,cny,len(gaps)))
    if variant=='T51':
        assert [r['key']for r in lines if r['key']in ('A/4','A/7')]==['A/7']
        print('Increment vs B44 USD %.2f purchases. Shop USD %.2f to %.2f'%(buy-base,*[total('USD',side,['shop','shared machining','PCBA preparation'])for side in ('low','high')]))
    if variant=='B44':base=buy
for r in rows('energy'):
    caps=[float(r[c+'Cap']) for c in 'DUA']
    wh=[float(r[c+'Wh']) for c in 'DUA']
    assert abs(sum(wh)-float(r['totalWh']))<1e-6
    if r['model']!='T51' or r['env']not in ('mild','cold'):continue
    m=[c-1.05*w for c,w in zip(caps,wh)]
    assert abs(min(m)-float(r['min_margin']))<1e-6
    if r['route'] in ('mixed3','mixed4','survey'):
        print('T51 %s %s total %.2f Wh, margins %+.2f / %+.2f / %+.2f Wh'%(r['route'],r['env'],sum(wh),*m))
        if r['env']=='mild' and r['route']=='mixed3':
            print('Allowable average D-side increment before 5%% %.3f W for three hours'%(m[0]/1.05/3))
            print('Allowable average A-side increment before 5%% %.3f W for three hours'%(m[2]/1.05/3))
