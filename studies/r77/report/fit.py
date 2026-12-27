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
L,E=map(Path,sys.argv[1:])
records=rows(L,'limits54')
for r in records:
    angle=math.radians(float(r['total_deg']))
    h=float(r['span'])/2
    b=float(r['installed_min'])/2
    radius=float(r['shaft_max'])/2
    # Accumulated tilt from the middle, projected pin ellipse, diagonal datum displacement, and 9 microns fixed reserve.
    available=b-h*math.tan(angle)-radius/math.cos(angle)-.009
    remain=available-math.sqrt(2)*float(r['offset_each'])
    near(remain,r['residual'],1.e-8)
    assert (remain>=.005)==(r['meets_screen']=='1')
    if r['case']=='selected':
        print(r['axis'],'remaining %.6f mm; allowable equal-axis offset at 0.005 mm screen %.6f mm'%(remain,(available-.005)/math.sqrt(2)))
assert {r['case']for r in records if r['axis']=='EL' and r['meets_screen']=='1'}=={'selected'}
for x in rows(L,'selection54'):
    p=float(x['hypothetical_independent_p'])
    n=int(x['first_n95'])
    def q(m):return sum(math.comb(m,j)*p**j*(1-p)**(m-j)for j in range(4,m+1))
    assert q(n-1)<.95<=q(n)
    near(q(n),x['p_at_n'])
print('Lot sampling assumes independent acceptance. Neither matched seat yield nor retention follows.')

