# SPDX-License-Identifier: MIT
"""Independent check of EE69 contact projections. All dimensions in mm except where marked."""
from pathlib import Path
import csv,sys,math
from collections import Counter
def read(n):
    with (Path(sys.argv[1])/(n+'.csv')).open() as f:return list(csv.DictReader(f))
bounds={r['id']:tuple(map(float,r['bound'].split())) for r in read('rack16')}
teeth=[k for k in bounds if k.startswith('cross_')]
pads={}
for t in teeth:
    a,b=[bounds['pad_'+t[6:]+'_'+s] for s in ('-1','1')]
    assert (a[0],a[3])==(b[0],b[3]) and (a[1]+a[4])/2==-56 and (b[1]+b[4])/2==56
    pads[t]=a[0],a[3]
# Contact intervals expressed in sliding tray coordinates.
sweep=[]
for i in range(504):
    c=-13.5-i
    overlaps={}
    for k,(lo,hi) in pads.items():
        x,y=max(lo-c,-154.5), min(hi-c,154.5)
        if y-x>=5:overlaps[k]=(x,y)
    sweep.append(overlaps)
fail=Counter()
records=read('capture')
for r in records:
    drop=set(r['failed'].split())
    label=r['case'];group=label.split('_')[0]
    if group in ('minus','plus'):
        drop.update(k for k in teeth if ('east' if group=='minus' else 'west') in k)
    if label=='both_racks_lost':drop.update(teeth)
    a=float(r['accel_g'])
    values=[]
    for station in sweep:
        pts=[v for k,v in station.items() if k not in drop]
        if pts:
            lhs,rhs=zip(*pts)
            radius=min(-min(lhs),max(rhs),-56 if label=='sole_destroyed' else 56)
            values.append(radius-20-93*a)
        else:values.append(-1000.)
    assert len(values)==int(r['positions']) and values.index(min(values))==int(r['where'])
    assert abs(min(values)-float(r['margin_mm']))<1e-6
    missed=sum(x<=0 for x in values)
    assert missed==int(r['nonpositive'])
    if a==.35:
        fail[label]+=missed
        if label in ('minus_one','plus_one'): assert abs(min(values)-3.45)<1e-7
print(len(teeth),'teeth',len(records),'sets of 504 samples. Nonpositive projections at 0.35 g')
for k in sorted(fail):print(k,fail[k])
print('One-spine break-even g under the rigid projection model',round((56-20)/93,6))
m=sum(float(r['volume'])*2.7e-6 for r in read('rack16')if r['id'].startswith(('pad_','spine_','cross_')))
for r in read('beam'):
    P=9.81*float(r['load_kg'])*(1+float(r['drop'])/float(r['arrest']))
    for k,v in [('F_N',P),('MPa',P*170*6/(12*24**2)),('tip_mm',P*170**3*4/(69000*12*24**3)),('tooth_assembly_kg',m)]:assert abs(v-float(r[k]))<1e-6
print('Partial external support kg',round(m,4),'peak bounding force N',round(max(float(r['F_N'])for r in read('beam')),3))
bad=[(r['h'],r['case'],r['names'])for r in read('later')if int(r['hits'])]
assert [(h,k)for h,k,n in bad]==[('15','lift_0.5_2'),('17','lift_0.5_2')]
print('Discharge tray clearance failures in enlarged swept gauges',bad)
