# SPDX-License-Identifier: MIT
"""Reconcile signed replacements and one-off versus batch procurement before any installation allowances."""
from pathlib import Path
from decimal import Decimal as D
import csv,sys,itertools
def tab(n):
    with (Path(sys.argv[1])/(n+'.csv')).open() as f:
        r=list(csv.DictReader(f))
    assert all(x['release']=='0' for x in r)
    return r
def total(rows,k):return sum(D(i[k]) for i in rows if i[k]!='open')
def near(x,y):assert abs(D(x)-D(y))<D('0.00001'),(x,y)
def unique(t):
    d={r['id']:r for r in t}
    assert len(d)==len(t)
    return d
s=tab('signed')
assert len(s)==len({(r['mode'],r['id'])for r in s})==388
add,remove=([r for r in s if r['mode']==k] for k in ('add','remove'))
assert (len(add),len(remove))==(246,142)
for side in ('RF_','LF_','RB_','LB_'):
    a=unique([r for r in add if r['id'].startswith(side)])
    near(total(a.values(),'kg'),'5.21396486')
    near(total([r for r in remove if r['id'].startswith(side)],'kg'),'-4.48414')
    for k,m in [('stator','.57'),('hub','0'),('wheel','2.44'),('motor','.75'),('raceIn','.041'),('raceOut','.041')]:
        near(a[side+k]['kg'],m)
change=total(s,'kg')
for r in tab('mass'):
    near(D(r['kg'])-D(r['old']),change)
print(f'4 replacement stations including the hub once, plus rail pair. Net {change:.6f} kg.')
# Blank checks count both plates and all sixteen rectangles. Nominal nesting only.
blanks=tab('stock')
part=unique(tab('station'))
edge=[];gap=[]
for x in blanks:
    w,h,t,a,b=map(D,[x[i]for i in ('w','h','th','x','y')])
    p=list(map(D,part[x['name']]['bounds'].split()))
    assert all(u<v for u,v in zip(sorted(p[i+3]-p[i] for i in range(3)),sorted([w,h,t])))
    edge.extend([a,b,D('304.8')-a-w,D('304.8')-b-h])
for x,y in itertools.combinations(blanks,2):
    if x['th']==y['th']:
        gap.append(max(D(q[k])-D(p[k])-D(p[w])for p,q in ((x,y),(y,x)) for k,w in (('x','w'),('y','h'))))
assert len(blanks)==16 and min(edge)>0 and min(gap)>0
print('Nesting minima, outside edge and between rectangles in mm',min(edge),min(gap))
cost=unique(tab('corner_cost'));allparts=unique(tab('coordinated'))
for k,r in cost.items():
    for j in ('low','high'):
        assert D(r['four_'+j])==D(allparts['G67-'+k][j]) if r['four_'+j]!='open' else allparts['G67-'+k][j]=='open'
assert len(allparts)==227 and sum(r['low']=='open' for r in allparts.values())==80
assert cost['brake']['four_low']=='open'
assert all(r['currency']=='USD' or r['low']=='open' for r in allparts.values())
assert sum(D(r['USD'])for r in tab('head_arm_correction'))==130
assert allparts['E-G-S']['low']=='859' and allparts['E-G-E']['low']=='799'
for c in tab('cost'):
    t=c['scenario']
    for group in ('first','four'):
        k=group+'_'+t
        refs=total([r for r in cost.values()if r['category']in ('index','stock')],k)
        shop=total([r for r in cost.values()if r['category']=='labor'],k)
        lots=total([r for r in cost.values()if r['category']=='allowance'],k)
        near(refs+shop+lots,c[group])
        print(t,group,'USD references / shop / other allowance',refs,shop,lots,'subtotal',refs+shop+lots)
    gross=total(allparts.values(),t)
    near(gross,c['partial_USD'])
    near(gross-D(c['old_G66_index_only']),D(c['delta_on_index'])+130)
    print(t,'USD nonstation subtotal',gross-D(c['four']),'partial total',gross,'80 rows unresolved')
    assert gross-D(c['four'])==total([r for r in allparts.values() if r['origin']!='G67'],t)

