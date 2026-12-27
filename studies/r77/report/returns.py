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
m=keyed(E,'tables/order','study')
for k in ['staged return','unloaded_negative','Axial handles only','Lower tool side feeds','key_late','tool_back','closed top']:
    x=m[k];print(k,x['blocked'],'blocked /',x['total'],x['denominator'])
assert m['staged return']['blocked']==m['unloaded_negative']['blocked']=='0'
assert sum(int(x['blocked'])for k,x in m.items()if k.startswith('closed '))==42
s=rows(E,'basis/radial71')
for x in s:
    side=float(x['delta_each_axis_mm'])
    loss=math.hypot(side,side)+2*float(x['tolerance_each_mm'])
    g=.88 if x['revision']=='D71' else (.33 if x['line']=='J' else .35)
    near(g-loss,x['min_bore_mm']);near(1.65-g-loss,x['min_overlap_mm'])
print('D71 ±0.10 radial tolerance, 0.10 required overlap, equal-axis upper bound %.4f mm. Other constraints can bind earlier.'%((.77-.2-.10)/math.sqrt(2)))
print('A clear path with the plug stationary does not discriminate successful extraction.')

