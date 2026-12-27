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
seq=keyed(S,'out/order','group')
d=rows(S,'out/draw')
path=[r for r in d if r['stage']=='P1']
hits=[r for r in path if int(r['hits'])]
parts=set(r['part'] for r in path)
assert len(path)==75 and len({r['dy_mm'] for r in path})==15 and len(parts)==5
assert Counter(p[k]['group'] for k in parts)=={'PS':4,'P1':1}
assert {p[k]['step'] for k in parts}=={'P1#1','PS#67','PS#68','PS#69','PS#70'}
obstacles={i for r in hits for i in r['obstacles'].split()}
assert len(hits)==7 and sum(int(r['hits'])for r in hits)==36 and len(obstacles)==11 and min(float(r['dy_mm'])for r in hits)==3
assert {p[k]['group']for k in obstacles}=={'ED-late','DD-late'}
assert 'P1' in seq['ED-late']['after'].split() and seq['DD-late']['after']=='ED-late'
assert all(p[k]['review_stage']=='9' for k in parts if p[k]['group']=='PS')
assert sum(r['stage']=='P1_unthread' and float(r['dy_mm'])==4.6 and int(r['hits'])==1 for r in d)==2
for r in rows(S,'skin/travel-window'):
    t=float(r['assumed_each_surface_error_mm'])
    lo,hi=3.9+2*t,4.57-2*t
    near(hi-lo,r['width_mm'])
    assert (lo+1e-7<4.2<hi-1e-7)==bool(int(r['inside_open_interval']))
a=rows(S,'out/access')
assert len(a)==40 and sum(int(r['hits'])>0 for r in a if float(r['stem_d'])==7)==12
assert len([r for r in a if float(r['stem_d'])==3.4 and int(r['hits'])==0])==20
shelf=[r for r in rows(S,'out/shelf') if int(r['hits'])]
assert len(shelf)==1 and shelf[0]['offset_mm']=='102' and shelf[0]['hits']=='2'
m=keyed(S,'out/bounded','stage')
w=rows(S,'out/witness')
assert len(w)==4 and all(float(r['box_common_mm3'])==0 for r in w)
assert m['vertical lift']['dz']=='5'
r=m['raised draw 1']
assert int(r['pairs'])==13*2366 and int(r['dy'])==184
near(float(r['min_AABB_gap_mm'])-float(r['pad']),.94)
assert sum(int(i['absent'])==23 for i in a if i['module']=='P1')==4
print('P1 draw involves one stage-16 panel and four stage-9 PS items. 36 overlaps with 11 obstacles in seven samples.')
print('4.20 stroke has zero lower margin at 0.15 per face. Interval vanishes at 0.1675. No captive motion proof.')
print('Shelf straight draw hits at 102. Alternative +5 up and 184 lateral leaves 0.94 after 1 expansion per recorded bound. No harness or hand model.')
