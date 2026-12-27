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
from itertools import product,combinations_with_replacement
G,H,E=map(Path,sys.argv[1:])
cut=keyed(H,'out/nest')
picks=keyed(H,'out/picks')
rem={};count=Counter()
for k,r in cut.items():
    code=r['shopping_line']
    assert picks[k]['line']==code.split('/')[0]
    blank=D(r['max_before_cut_mm'])+D(r['kerf_mm'])+D(r['face_mm'])
    rem[code]=rem.get(code,D(r['bar_basis_mm']))-blank
    assert rem[code]==D(r['remaining_mm'])>=0
    if code in ('S60','S72'):count[blank]+=1
assert len(cut)==82 and count=={D('54.689'):40,D('106.378'):8}
assert cut.keys()-keyed(G,'out/cuts').keys()=={k for k,v in keyed(H,'out/assign').items() if v['source_family'] in ('crush6','crush8','crushShort','riser')}
assert rem['G75-1180']==D('183.7') and rem['G75-14952']==D('218.8')
print('82 unique cuts, including 20 from the residual lot. Flat remainder',rem['G75-1180'],'mm. Tube remainder',rem['G75-14952'],'mm.')
# Hold blank sizes fixed, enumerate both length choices and all integer splits.
bars=keyed(H,'out/blanks','inches')
for k,x in bars.items():assert (D(k)-D(x['minus_inch']))*D('25.4')==D(x['min_mm'])
eligible=[]
best=None
for a,b in combinations_with_replacement(bars,2):
    money=sum(D(bars[k]['unit_USD']) for k in [a,b])
    for i,j in product(range(41),range(9)):
        gaps=[D(bars[k]['min_mm'])-D('54.689')*n-D('106.378')*m for k,n,m in [(a,i,j),(b,40-i,8-j)]]
        if min(gaps)>=0:eligible.append((money,-min(gaps),a,b,i,j,gaps))
lowest,minneg,a,b,i,j,r=min(eligible)
assert (lowest,a,b)==(D('50.48'),'60','72')
print('Lowest eligible two-bar price USD',lowest,'for',a,b,'inches. Listed smaller remainder',min(rem['S60'],rem['S72']),'mm.')
print('Same two bars maximizing the smaller remainder:',i,'short and',j,'long on 60 inches,',40-i,'short and',8-j,'long on 72. Remainders',*r,'mm.')
# Preserve the 32 previous blanks as one lot if splitting would create a second setup.
print('Screen only. Both bars would share work. No savings or process approval.')

