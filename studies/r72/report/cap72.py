# SPDX-License-Identifier: MIT
"""Translate G71 coil-only sensitivity onto the separate EE72 same-drive mass law.
This is an exclusion test. No real replacement motor demand is given.
"""
import sys,csv
from pathlib import Path
g,e=map(Path,sys.argv[1:])
def rows(root,name):
    with (root/(name+'.csv')).open()as f:return list(csv.DictReader(f))
f={r['id']:r for r in rows(e,'energy') if r['route']=='mixed3'and r['env']=='mild'}
p=[r for r in rows(g,'power') if r['base']=='park'and r['trip']=='mixed3'and r['env']=='mild'and r['n']=='100'and float(r['factor'])==1.]
coil=next(r for r in p if r['part'].startswith('S1'))
h=sum(float(r['s']) for r in rows(e,'duty') if r['id']=='B44' and r['route']=='mixed3'and r['move']=='1')/3600
recover=lambda watts:1.05*4*(20-watts)*h/.89
pickup=(37.5-9.4)*100*.8/3600
out=9.4+pickup/h
improvement=recover(out)-recover(17)
assert abs(improvement-float(coil['recovered_Wh']))<1e-5
den=float(f['B44']['Dnet'])
cost=den-float(f['G71mass']['Dnet'])
assert abs(float(f['G71mass']['kg'])-145.3372408)<1e-6
wide=float(coil['drive_reserve'])
tight=float(f['coldPark']['Dnet'])-cost+recover(out)
print('Mild 3 h, charged model. G71 announced S1, 100 pickups, coil-only saving over 17 W %.2f Wh.'%improvement)
print('B44 based apparent %+.2f Wh minus mass scaling %.2f Wh yields %+.2f Wh.'%(wide,cost,wide-cost))
print('EE72 narrower parked scope including mass scaling yields %+.2f Wh.'%tight)
print('Maximum steady W/coil under that scope and pulse assumption %.3f.'%(9.4+tight*.89/(4*h*1.05)))
assert wide>0 and tight<wide-cost<0
conflicts=[r['id']for r in rows(g,'substitutions') if r['brake']=='S1_08' and float(r['mm3'])>0]
print('Independent exclusion from reported positive-volume gauges:',', '.join(conflicts))
print('No real motor equivalence, no qualified isolation, no support for adoption.')

