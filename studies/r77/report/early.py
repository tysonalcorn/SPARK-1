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
rail=rows(G,'out/precedence')
assert len(rail)==32
assert sum(bool(r['socket']) for r in rail)==4 and sum(bool(r['holder']) for r in rail)==12
assert all(not r['socket'] or r['holder'] for r in rail)
assert all(int(v.split('@')[1])>int(r['phase']) for r in rail for v in r['defer'].split())
print('Phase 2 before all 12 late holder hits, including 4 socket hits. This covers axial access only.')
order=keyed(H,'out/order','screw')
sw=rows(H,'basis/head_sweep')
box=keyed(G,'basis/s71_station')
assert len(order)==16 and len(sw)==78
assert sum(r['head_side']=='above' for r in order.values())==12
for c,np in [('reference',26),('radial025',27)]:
    hits=[r for r in sw if r['case']==c and float(r['common_mm3'])>1e-6]
    assert len(hits)==np and len(set(r['stud'] for r in hits))==10
    assert min(int(r['phase'])for r in hits)==3
    table={r['stud']:r for r in hits if r['body']=='G60_table'}
    assert {order[k]['step'] for k in table}=={'DB#7','DB#16','F0#17','F0#20','F0#37','F0#40'}
    bounds=box['G60_table']
    # Compare projected table bounds against the 16 corridors. Positive area alone proves no solid contact.
    candidates=set()
    for k,r in order.items():
        size=box[k]
        x,y=[.5*(float(size[a])+float(size[a.upper()])) for a in 'xy']
        z0,z1=map(float,(size['z'],size['Z']))
        if r['head_side']=='below':
            z1=z0+6
        else:
            z0=z1-8
            z1=z0+8+float(r['L_mm'])
        d=(13.27 if r['step'].startswith('DB') else 13.44) if c=='reference' else 13.94
        if y-d/2<float(bounds['Y']) and y+d/2>float(bounds['y']) and float(bounds['x'])<x<float(bounds['X']) and z1>float(bounds['z']) and z0<float(bounds['Z']):candidates.add(k)
    assert candidates==set(table),(candidates,set(table))
    # Infer equivalent occupied thickness, do not reconstruct a table from its outside box.
    thick=[float(r['common_mm3'])/(math.pi*(float(r['diameter'])/2)**2) for r in table.values()]
    assert all(3.9997<=t<=4.0001 for t in thick)
    print(c,np,'recorded solid pairs on 10/16 late entries. Six table conflicts, equivalent section %.5f–%.5f mm.'%(min(thick),max(thick)))
assert {r['stud'] for r in rows(G,'out/tie_after_table') if float(r['mm3'])>0}=={k for k in table if k.endswith('tie')}
print('Group all 12 M8 entries ahead of table. Do not move the four upward M6 table fasteners to that group.')
