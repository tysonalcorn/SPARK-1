# SPDX-License-Identifier: MIT
"""Replay changes to one shared B44 estimate. Python 3, argument G72 results."""
from pathlib import Path
import csv
import sys

def rows(name):
    with (Path(sys.argv[1])/(name+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

def same(a,b):
    assert abs(float(a)-float(b)) < 0.000005, (a,b)

items=rows('BOM')
priced=[r for r in items if r['case']=='included_B44' and r['currency']=='USD' and r['extended_low']!='TBD']
dollars=lambda line:sum(float(r['extended_'+line]) for r in priced)
cny=sum(float(r['extended_low']) for r in items if r['currency']=='CNY' and r['case']=='included_B44')
assert cny==4*2279
proof=rows('price_mass')
for r in proof:
    key=r['config']
    delta=sum(float(a['kg']) for a in rows('signed') if a['study']==('station' if key=='joined6' else 'split' if key=='split6' else 'base_none'))
    same(delta,r['delta_kg'])
    same(129.74526796+delta,r['trial'])
    same(129.74526796+7.4+delta,r['growth'])
    same(129.74526796+7.4+delta-145.33724080,r['compared_to_g71'])
    extra=0 if key=='B44' else sum(float(a['extended_low']) for a in items if a['case']=='plus_either_six' and a['extended_low']!='TBD')
    same(extra,0 if key=='B44' else 8*(.55+.06))
    for col,hours,tag,base in [('low',{'B44':0,'joined6':.75,'split6':1.5},'four_USD',13685.2529),('high',{'B44':0,'joined6':2,'split6':3.5},'four_USD_hi',20475.2529)]:
        upgrade=extra+hours[key]*90
        same(upgrade+dollars(col),r[tag])
        same(upgrade+base,r['project_USD_'+col])
    assert r['complete']=='0' and r['release']=='0' and int(r['base_open'])==85
    print('%s trial %.3f and growth %.3f kg. Four stations USD %.2f to %.2f plus CNY %.0f, partial.'%(key,float(r['trial']),float(r['growth']),float(r['four_USD']),float(r['four_USD_hi']),cny))
p=rows('power')
index=lambda r:(r['study'],r['route'],r['env'])
base={index(r):float(r['DWh_spare']) for r in p if r['scenario']=='baseline'}
assert len(base)==63 and len(p)==1386
for r in p:
    a,h,t={'as_assumed':(20,20,0),'040':(16.5,1.4,.2),'050':(16.5,1.4,.2),
        'pair050':(33,2.8,.2),'40260':(28**2/7.56,8**2/7.56,1),'40262':(28**2/7.22,8**2/7.22,1)}[r['code']]
    hours={'mixed3':1.85,'mixed4':2.46666667,'survey':4.52134778}[r['route']]
    wh=4*(hours*(h-20*(r['scenario']!='additional'))+(a-h)*t*int(r['cycles_per_corner'])/3600)
    same(base[index(r)]-wh*1.05/.89,r['DWh_spare'])
    same(4*a,r['peak_coils4_W'])
    assert r['qualified']=='0'
    if index(r) in [('B44','mixed3','mild'),('coldPark','mixed3','mild')] and (
       (r['code']=='40260' and r['scenario']=='replacement') or
       (r['study']=='B44' and r['cycles_per_corner']=='60' and r['code'] in ('as_assumed','050'))):
        print('%s mild 3 h %s %s x%s margin %.2f Wh, four coils %.1f W peak.'%(r['study'],r['code'],r['scenario'],r['cycles_per_corner'],float(r['DWh_spare']),4*a))
space=rows('brake_space')
assert len(space)==48 and all(r['external_shaft']=='0' for r in space)
assert sum(float(r['mm3'])>0 for r in space)==44
assert all((float(r['mm3'])==0)==(r['face']=='back' and r['code']=='BXR40') for r in space)
print('1386 electrical rows agree as deltas over fixed mass estimates. 44/48 gauges clash. Remaining four lack an output interface.')
