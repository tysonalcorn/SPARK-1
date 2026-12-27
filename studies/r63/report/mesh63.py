# SPDX-License-Identifier: MIT
"""S58 original binary STL verification only, never machine instructions."""
import csv,hashlib,sys
from pathlib import Path
import struct,math,collections
d=Path(sys.argv[1])
def load(k):return list(csv.DictReader((d/'out'/(k+'.csv')).open()))
source={x['file']:x for x in load('print')+load('outer')}
plates={x['name']:x for x in load('plates')}
assert len(plates)==len(source)==26 and set(plates)==set(source)
for f,r in sorted(source.items()):
    p=d/'panels'/f
    assert hashlib.sha256(p.read_bytes()).hexdigest()==(r.get('SHA256') or r['sha256'])
    b=p.read_bytes()
    n,=struct.unpack_from('<I',b,80)
    assert len(b)==84+n*50
    parent={}
    def root(a):
        while a!=parent[a]:parent[a]=parent[parent[a]];a=parent[a]
        return a
    sums=[];cnt=collections.Counter();balance=collections.Counter();deg=0
    for t in struct.iter_unpack('<12fH',b[84:]):
        u,v,w=t[3:6],t[6:9],t[9:12]
        if len({u,v,w})!=3:deg+=1;continue
        sums.append((u[0]*(v[1]*w[2]-v[2]*w[1])+u[1]*(v[2]*w[0]-v[0]*w[2])+u[2]*(v[0]*w[1]-v[1]*w[0]))/6)
        for a,d1 in [(u,v),(v,w),(w,u)]:
            h=(a,d1) if a<d1 else(d1,a)
            cnt[h]+=1
            balance[h]+=1 if a<d1 else -1
            parent.setdefault(a,a);parent.setdefault(d1,d1)
            parent[root(a)]=root(d1)
    closed=all(k==2 for k in cnt.values())
    oriented=not any(balance.values())
    count=len({root(z)for z in parent})
    volume=math.fsum(sums)
    rot=int(plates[f]['orientation'])
    x,y,z=(max(k)-min(k)for k in zip(*parent))
    if rot:y,z=z,y
    edge=min((256-x)/2,(256-y)/2)-5
    CAD=float(r.get('cad_mm3')or r['volume_mm3'])
    assert abs(volume-float(r.get('mesh_mm3')or r['mm3']))/CAD<.0001
    print(f,rot,'closed',int(closed),'oriented',int(oriented),'components',count,'collapsed',deg,'min edge after 5mm brim %.2f mm, Z %.2f, volume discrepancy %+.4f%%'%(edge,z,100*(volume-CAD)/CAD))
print('Geometry only. Closed and oriented edge checks skip collapsed-index triangles. Need actual Creator 5 Pro profile. No release.')
