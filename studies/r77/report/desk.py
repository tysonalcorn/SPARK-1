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
u=keyed(E,'tables/units','purchase')
def price(tags):
    group=defaultdict(D)
    for k in tags.split():
        r=u['BOM/'+k]
        if r['reference']:group[r['cc']]+=D(r['reference'])
    return group
desk=price('K1 K2 K3 K76a K76b')
a=price('A1 A2 A3 A4 A11 payload/USB-04 U8 U9 U12 A5 A6 A7 A8 A9 A10 A13 A14')
assert a=={'USD':D('678.29'),'EUR':D('261.97')}
assert a['USD']+price('V76')['USD']==D('692.28')
comp=rows(E,'tables/comparisons')
for r in comp:
    assert r['add_to_station']=='0' and D(r['extended_USD'])==D(r['qty'])*D(r['unit_USD'])
guard=sum(D(r['extended_USD'])for r in comp if r['group']=='guard')
assert desk['USD']==D('113.12') and guard==D('7.40')
owner=[r for r in rows(E,'basis/labor') if r['party']=='owner']
assert [sum(int(v['hours_'+c]) for v in owner)for c in ['low','high']]==[6,13]
print('Separate conditional desk stock USD',desk['USD']+guard,'incl guard',guard,'plus 6–13 owner review hours. No shop/verification coverage.')
print('Computer Assist USD',a['USD'],'and EUR',a['EUR'],'excludes absent V76. This includes previously covered lines.')
covered=price('J52-P J52-S J52-H J52-B U52-H U52-B')['USD']
partial=price('W76a W76b L44/L44-069')['USD']
near(covered,11.26);near(partial,140.72)
print('Connector references already in station USD',covered,'and shared partial wire/resistor stock USD',partial,'. No extra lots.')

