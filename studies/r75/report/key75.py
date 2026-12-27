# SPDX-License-Identifier: MIT
"""L52. Compare local key translations with host table, not host solids."""
from pathlib import Path
import sys,csv
import cadquery as cq
from collections import Counter
p=Path(sys.argv[1])
def read(name):
    with (p/(name+'52.csv')).open()as f:return list(csv.DictReader(f))
def bodies(name,n):
    D=cq.importers.importStep(str(p/(name+'52.step'))).val().Solids()
    assert len(D)==n
    out={}
    for q,r in zip(D,read(name),strict=True):
        assert q.isValid() and abs(q.Volume()-float(r['mm3']))<1e-5
        out[r['part']]=q
    return out
def bbox(q):
    b=q.BoundingBox()
    return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
local={k:q for k,q in bodies('low',42).items() if not k.startswith(('D70_hatch','D70_capbolt'))}
tool=bodies('offset',5)
data=read('key')
assert len(data)==len({(r['drop'],r['error'],r['Y'])for r in data})==204
zseen=Counter()
pairs=0
for d in (7,7.5,8,8.75):
    for dx in (-.2,0,.2):
        contacts=[q.translate((0,0,-d)) if k.startswith('J_body')else q for k,q in local.items()]
        contacts.extend(q.translate((dx,0,-d))for k,q in tool.items() if k.startswith('J_jaw'))
        boxes=[bbox(q)for q in contacts]
        for r in data:
            if float(r['drop'])!=d or float(r['error'])!=dx:continue
            assert int(r['hits'])==0
            key=tool['J_key'].translate((dx,float(r['Y']),-d))
            b=bbox(key)
            for c,q in zip(boxes,contacts):
                if all(min(c[i+3],b[i+3])-max(c[i],b[i])>1e-6 for i in range(3)):
                    assert key.intersect(q).Volume()<1e-6
                    pairs+=1
            zseen[d]+=1
    assert zseen[d]==51
print(f'Key exit, 204 local translations clear after hatch and cap bolts omitted. {pairs} positive box pairs.')
a=read('access')
def stage(n,d=None,e=None):
    rows=[x for x in a if x['stage']==n and (d is None or d==float(x['d_mm'])) and (e is None or e==float(x['offset_bin']))]
    return tuple(sum(int(x[k])for x in rows)for k in ['blocked','checks'])
assert all(stage('key_exit',d)==(0,51)for d in (7,7.5,8))
assert stage('key_exit',8.75)==(33,51)
assert stage('unmate_target',e=.5)==(20,50)
assert stage('unmate_key_left')==(25,25)
assert stage('driver_closed')==(6,6) and stage('lock_closed')==(5,5)
assert stage('driver_preclosure')==(0,6) and stage('lock_preclosure')==(0,5)
print('Host table only, 7 through 8 mm in three stages 0/153 hits, 8.75 mm 33/51. Key retained 25/25 hit.')
print('Half-mm release tool offset 20/50 blocked. Six lower drivers and five lock approaches all blocked after closure.')
print('No host, actual latch, handling stability, mating force or harness slack proof.')
