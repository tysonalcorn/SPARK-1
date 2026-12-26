# SPDX-License-Identifier: MIT
"""Portable checks of G48 saved tables. Digital evidence, no approvals."""
import csv,sys
from pathlib import Path
p=Path(sys.argv[1] if len(sys.argv)>1 else 'results')
def data(n):
    with (p/(n+'.csv')).open()as f:
        return list(csv.DictReader(f))
def close(a,b):assert abs(float(a)-b)<.0001,(a,b)
m=data('replace_mass')
close(sum(float(a['kg'])for a in m[:-1]),float(m[-1]['kg']))
for d in 'xyz':
    close(sum(float(a['kg'])*float(a[d])for a in m[:-1])/float(m[-1]['kg']),float(m[-1][d]))
assert len(data('qa'))==7 and sum(int(r['step_solids']) for r in data('qa'))==221
t=data('comparison_map')
assert len(set((i['model'],i['occurrence'])for i in t))==len(t)==221
assert len(set(i['group']for i in t))==46
assert len(data('underbody'))==46 and all(r['hits']=='0' for r in data('underbody'))
assert len(data('receiver_whole'))==14 and all(r['hit']=='0'for r in data('receiver_whole'))
assert len(data('pilot_fit'))==50 and all(r['hit']=='0'for r in data('pilot_fit'))
assert sum(int(r['passive_geometry']) for r in data('yaw_limit'))==80
for r in data('tilt'):
    assert (int(r['hits'])>0)==(float(r['lift'])==.25 and float(r['outward'])==0)
for m,b in [('G48',15.8993274),('G47',1.55412375)]:
    close(min(float(r['origin']) for r in data('box_door') if r['model']==m and abs(float(r['yaw']))==5),b)
a=data('authority')
for level,n in [(0,0),(.33,22),(1,31)]:
    t=[r for r in a if r['lost']in ('02','13')and float(r['lateral'])==level]
    assert len(t)==32 and sum(int(r['possible'])for r in t)==n
assert len(data('index_scene'))==9 and len(data('index_collisions'))==145
assert len(data('index_option'))==115 and len(data('partition'))==9
assert all(not int(r['hit']) for r in data('partition_fit')+data('index_collisions'))
close(next(r['gap_sleeve'] for r in data('index_scene') if float(r['angle'])==-1),12.25412388)
close(next(r['mm3'] for r in data('jaw') if r['jaw']=='G46_lo'and r['target']=='S25_sleeve'and float(r['deg'])==1),152.3167724)
assert len(data('skin_pairs'))==176 and sum(int(r['hit']) for r in data('skin_pairs'))==99
assert len(set(r['other'] for r in data('skin_pairs') if int(r['hit'])))==16
print('Tables reconciled. Mobility, manipulation and physical service remain on hold.')
