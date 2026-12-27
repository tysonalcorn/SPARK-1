# SPDX-License-Identifier: MIT
"""Analytic slack envelope, plus separate counts of host-reported samples."""
import csv, math, sys
from pathlib import Path
def rows(k):
    a=list(csv.DictReader((Path(sys.argv[1])/(k+'.csv')).open()))
    assert all(r['release']=='0' for r in a)
    return a

def projected(length,R):
    # Four equal circular turns of arc length L/4 have total axial projection
    # 4 R sin(L/4R), maximum lateral span 2 R (1 - cos(L/4R)).
    return 4*R*math.sin(length/(4*R))
a=rows('service')
assert len(a)==42
for name,span,offset,requirement in [('J',141.83,3.95,36.07),('U',119,2.05,22.80)]:
    q=[r for r in a if r['link']==name]
    assert len(q)==21
    limits=[]
    for r in q:
        L=span+float(r['pre'])
        R=float(r['R'])
        d=float(r['stroke'])
        assert abs(span-d-projected(L,R))<1e-6
        assert abs(float(r['inner'])-(R-offset))<1e-6
        assert abs(2*R*(1-math.cos(L/(4*R)))-float(r['max_throw']))<1e-6
        max_stroke=span-projected(L,requirement+offset)
        assert int(d<=max_stroke)==int(r['pass_radius'])
        limits.append(max_stroke)
    inner=min(float(r['inner']) for r in q if float(r['stroke'])==16)
    print(f'{name} radius-only stroke boundary {min(limits):.4f} to {max(limits):.4f} mm. At 16 mm, minimum inside radius {inner:.4f} mm. Excess {inner-requirement:.4f} mm.')
    if name=='J':assert 16<min(limits)<=max(limits)<18
a=rows('insertion')+rows('check')
for key,count,bad in [('pull ',10,0),('bow (',8,0),('axial ',68,0),('feed (',24,7),('closed negative',1,1)]:
    q=[r for r in a if r['test'].startswith(key)]
    assert (len(q),sum(int(r['hits'])>0 for r in q))==(count,bad)
    print(f"Reported {key.strip(' (')} with interference {bad}/{count} poses")
print('Unloaded fork axial poses do not cover feed or capture. These are sample counts, not continuous host clearances.')
