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
old=keyed(H,'basis/s63_Pindex')
parts=keyed(G,'basis/s71_station')
ids=keyed(G,'out/occurrences','s_id')
trans=keyed(H,'out/assign')
slots=keyed(G,'basis/s71_assembly')
families={k:r['lot'] for r in rows(H,'basis/s63_scope') if r['owner']=='S66' for k in r['ids'].split()}
assert trans.keys()==old.keys()==keyed(G,'out/adjacent').keys()
assert families.keys()-old.keys()==keyed(H,'out/siblings').keys()
assert len(old)==52 and len(parts)==len(slots)==391 and len(ids)==374
for k,p in trans.items():
    for f in 'x y z X Y Z mm3'.split(): near(parts[k][f],old[k][f],1e-5)
    assert p['parent']=='63-S66' and float(p['extra_kg'])==0
    assert slots[k]['native_index']==p['native_index']==parts[k]['index']
    assert p['STEP']==slots[k]['STEP']+'#'+slots[k]['ordinal']
    assert (k in ids)==(p['prior_crosswalk']=='context')
    assert families[k]==p['source_family']==old[k]['lot']
    near(old[k]['kg'],p['existing_kg'])
assert len(ids.keys()&old.keys())==44
assert {int(slots[k]['ordinal']) for k in old.keys()-ids.keys()}=={23,25,33,35,43,45,53,55}
mass=sum(float(p['kg']) for p in old.values())
near(mass,1.376721952)
print('52 pre-existing pieces, 44 crosswalk matches + 8 new index links. Total %.6f kg inside parent. No added mass.'%mass)
print('Unreconciled residual parent is open. Twelve other indexed siblings remain distinct.')
rows4=[p for p in old.values() if p['lot']=='M6x75']
difference=sum(float(p['kg'])*1000-float(p['mm3'])*.00785 for p in rows4)
assert len(rows4)==4
near(difference,.159896,2e-6)
print('Recorded minus 7.85 g/cm³ four-screw comparison %.4f g. No mass credit.'%difference)
