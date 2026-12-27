# SPDX-License-Identifier: MIT
"""Offline comparison, millimetres unless stated. Assertions required."""
import sys, csv, math, hashlib
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as D
if not __debug__: raise RuntimeError('Use Python with assertions enabled')
def rows(root,name):
    with (root/(name+'.csv')).open(encoding="utf-8") as f:
        data=list(csv.DictReader(f))
    assert data and all(r.get('release','0')=='0' for r in data)
    return data
def keyed(root,name,key='id'):
    a=rows(root,name)
    t={r[key]:r for r in a}
    assert len(t)==len(a)
    return t
def near(x,y,tol=1e-6):
    assert abs(float(x)-float(y))<tol,(x,y)
G,H,E=map(Path,sys.argv[1:])
order=rows(H,'out/order')
projections=Counter()
for r in order:
    pitch=1.25 if r['head_side']=='above' else 1.
    exposed=float(r['L_mm'])-float(r['modeled_grip_mm'])-float(r['candidate_nut_max_mm'])
    near(exposed,r['free_nom_mm']); near(exposed-2*pitch,r['after_two_pitch_mm'])
    projections[round(exposed,2)]+=1
assert projections=={1.1:4,5.9:8,8.7:4}
print('Projection counts',sorted(projections.items()),'mm. Four 75 mm screws miss two pitches by 0.9 mm with 5.7 mm nuts.')
tips=rows(G,'out/table_tip')
for key in ['long_padded','socket']:
    a=[p for p in tips if p['case']==key]
    assert len(a)==4 and all(float(p['common_mm3'])==0 for p in a)
    print(key,'min recorded clearance %.3f mm'%min(float(p['clearance']) for p in a))
delta=float(next(p['extended'] for p in rows(H,'out/excluded') if p['item'].startswith('6552')))-float(keyed(H,'out/shopping','line')['T75']['extended'])
near(delta,.28)
print('80 mm comparison only, 6.1 mm nominal free. +USD %.2f excludes washers, locking and approval.'%delta)
for r in rows(G,'out/stack'):
    near(float(r['min_projection'])-2,r['nominal_pitch_screen'])
    if r['comparison']=='high12':print(r['group'],'minimum modeled protrusion',r['min_projection'],'mm, washer ID',r['washer_ID_CAD'],'vs listing',r['washer_ID_reference_min'])

