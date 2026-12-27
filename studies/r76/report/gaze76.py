# SPDX-License-Identifier: MIT
"""Solve linkage closure independently and count the separate local motion and host tool records."""
import csv, math, sys
from pathlib import Path
from itertools import product
from collections import Counter

root=Path(sys.argv[1])
def data(key):
    rows=list(csv.DictReader((root/(key+'53.csv')).open()))
    assert rows and all(r['release']=='0' for r in rows)
    return rows

states=data('states')
assert Counter(r['stage']for r in states)=={'target':1323,'extra':120,'shutter':88,'negative':10}
tested={(float(r['azimuth']),float(r['elevation']),float(r['shutter'])) for r in states if r['stage']!='negative'}
assert len(tested)==1531
assert set(product(range(-10,11),range(-10,11),(0,45,90)))<=tested
assert all((0,0,d)in tested for d in range(91))
assert sum(int(r['new_positive'])for r in states if r['stage']!='negative')==0
errors=[]
for r in states:
    for angle,horn in [(float(r['azimuth']),float(r['azHorn'])),(-float(r['elevation']),float(r['elHorn']))]:
        a=math.radians(angle)
        b=math.radians(horn)
        # Tip of an 18 mm crank and the opposing 6 mm horn on their respective pivots.
        dx=33-18*math.sin(a)+6*math.sin(b)
        dy=18*math.cos(a)-12-6*math.cos(b)
        errors.append(abs(math.hypot(dx,dy)-33))
assert max(errors)<1e-8
print('1531 distinct local records. Both 33 mm link lengths close within 1e-8 mm across the model, including ten negative controls.')
for table,offset,n in [('bias',.043,464),('play',.051,208)]:
    a=data(table)
    q=[r for r in a if float(r['r'])==offset]
    assert len(q)==n and all(int(r['hits'])==0 for r in q)
    assert sum(int(r['hits']) for r in a if float(r['r'])==.06)==16
    assert max(abs(float(r['closure'])) for r in q)<1e-8
    print(f"{table} record at {offset:.3f} mm, {n} sampled clear, maximum pupil displacement {max(float(r['pupil_offset'])for r in q):.3f} mm. Separate fit assumption.")
a=data('indicator')
assert len(a)==810 and all(r['visible']=='1' for r in a)
assert {int(r['blade']) for r in a}=={0,90}
print('810 lamp projections across open and closed endpoint states. Visibility alone cannot prove power status or privacy.')
for stage,bad in [('cartridge',0),('pre',9),('closed',42)]:
    q=[a for a in data('integrated') if a['stage']==stage]
    assert {r['tool']:int(r['n']) for r in q}=={'bit':24,'down':9,'top':9}
    assert sum(int(r['blocked']) for r in q)==bad
    assert not bad==9 or all(r['blocked']=='0' for r in q if r['tool']!='top')
    print(f'{stage} blocked {bad}/42 tool placements. Host record only.')

