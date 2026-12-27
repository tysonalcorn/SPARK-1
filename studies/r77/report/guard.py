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
E=Path(sys.argv[1])
counts=Counter()
for r in rows(E,'tables/desk_limits'):
    delta=math.hypot(float(r['shank_dX']),float(r['shank_dY']))
    clear=(.1 if r['variant']=='RAF' else .3)-delta
    near(r['spacer_radial'],clear)
    near(r['panel_radial'],.3-delta)
    near(r['nominal_tip_mm'],20-1.5-9-1.5-3-2.4)
    counts[r['variant']]+=clear<-1e-8
    counts[r['variant']+' zero']+=abs(clear)<1e-8
assert counts['RAF']==12 and counts['gauge']==0 and counts['RAF zero']==4
print('RAF 3.2 mm bore: 12/24 bind, 4/24 exactly touch. Equal-axis offset must stay below %.5f mm for positive clearance.'%(.10/math.sqrt(2)))
clear=min(float(x['mm'])for x in rows(E,'basis/packing')if x['b']=='wrap')
for r in rows(E,'tables/binding'):
    near(clear-.064*float(r['plies'])-float(r['shift_mm']),r['outer_gap_mm'])
print('Bundle nominal radial room %.5f mm. Two wraps leave %.5f before offset. No positive retention claim.'%(clear,clear-.128))

