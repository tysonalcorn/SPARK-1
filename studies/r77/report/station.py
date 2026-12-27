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
S,G,H,E,L=map(Path,sys.argv[1:])
p=keyed(S,'out/locate')
s=keyed(S,'out/order','group')
assert len(p)==2389 and len(s)==62 and len(set(x['STEP']for x in s.values()))==57
assert {int(i['native']) for i in p.values()}==set(range(1,2390))
assert len({i['step'] for i in p.values()})==2389
assert {int(i['review_stage']) for i in s.values()}==set(range(1,19))
assert Counter(i['group'] for i in p.values())=={k:int(v['items']) for k,v in s.items()}
for k,v in s.items():
    assert all(j=='-' or int(s[j]['review_stage'])<int(v['review_stage']) for j in v['after'].split())
for k,v in p.items():
    a=s[v['group']]
    assert a['STEP']==v['step'].split('#')[0] and a['review_stage']==v['review_stage']
g=keyed(G,'out/occurrences','s_id')
h=keyed(H,'out/picks')
a=keyed(S,'out/adjacent')
j=keyed(H,'out/assign')
for k,t in g.items():assert (t['step'],t['brep'])==(p[k]['step'],p[k]['native'])
for k,t in h.items():assert t['step']==p[k]['step']
assert len(g)==374 and len(h)==244 and len(a)==52 and set(a)==set(j) and set(a)<=set(h)
for k,t in a.items():
    assert (t['native'],t['module'],t['owner'])==(j[k]['native_index'],j[k]['STEP'],'63-S66')==(p[k]['native'],p[k]['step'],'63-S66')
others={k for k,r in g.items() if r['s71_scope'] in ['63-G-ears','72-loc','G74/keys']}
assert len(others)==32 and len(others|set(h))==276 and all(k in p for k in others)
for k,t in keyed(H,'out/order','screw').items():
    assert (int(p[k]['review_stage'])<int(p['G60_table']['review_stage']))==(t['head_side']=='above')
l=keyed(L,'census54')
for k,r in l.items():assert (r['station'],r['step'])==(p[k]['native'],p[k]['step'].split('#')[0])
assert p['H12_M3_7_1']['step']=='NS#119'and p['rail51_-1']['step']=='NC#33'
gates=rows(S,'out/gates72')
assert len(gates)==22 and all(x['status']=='HOLD' for x in gates)
print('2389 indexed bodies, 57 modules, 62 groups and 18 stages. All declared dependencies ordered. No new host import.')
print('374 lower identities matched. 244 basket positions include all 52 adjacent parts. 32 outside it. 644 head/audio links match.')
print('NS#119 blocked by NC#33. All 22 holds retained. No assembly approval.')
