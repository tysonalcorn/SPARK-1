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
fail=Counter()
for r in rows(E,'tables/camera'):
    v,t,i,e,m=map(float,[r[x] for x in ['Vin_V','T_C','A','added_ohms','section_m']])
    R=2*.239*m*(1+.00393*(t-20))+.270+.165+e
    near(R,r['loop_ohm']);near(v-i*R,r['camera_V'])
    fail['no lamps']+=v-i*R<4.75
for r in rows(E,'tables/lamps'):
    v,t,i,sw=map(float,[r[x]for x in ['Vin','temp_C','camera_A','switch_ohm']])
    R=.27+.1+.239*2*1.2*(1+.00393*(t-20))+sw
    # Solve the load line numerically and compare the exact root to each stored result.
    lo,hi=0,v
    for _ in range(55):
        u=(lo+hi)/2
        current=i+3*max(0,u-1.8)/990
        if v-current*R>u:lo=u
        else:hi=u
    near(u,r['load_V']);near(current,r['total_A'])
    allowable=(v-4.75)/(i+3*(4.75-1.8)/990)-(R-sw)
    near(allowable,r['allowed_switch_ohm'])
    fail['with lamps']+=u<4.75
    if v==5 and i==.2 and sw==.165:
        limit=(v-4.75)/R-3*(4.75-1.8)/990
        print('%.0f C, %.6f V at %.3f mA combined, switch limit %.3f mOhm, camera limit %.3f mA'%(t,u,current*1000,allowable*1000,limit*1000))
        if t==60:assert v-.2*R>4.75>u
assert fail['with lamps']==23
print('23/36 with lamps miss 4.75 V. 71 mOhm is an IC comparison only. The screen is provisional.')

