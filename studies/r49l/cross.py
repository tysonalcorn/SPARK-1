from common import *
import numpy as np
from collections import Counter
stl=zipfile.ZipFile(io.BytesIO(z.read('oriented.zip')))
rows=table('plates')
assert len(rows)==len(stl.namelist())==8
for r in rows:
 raw=stl.read(r['id']+'.stl')
 assert sha256(raw).hexdigest()==r['mesh_sha256']
 p=np.frombuffer(raw,dtype=np.dtype([('n','<3f'),('xyz','<f4',(3,3)),('attrib','<u2')]),offset=84)['xyz'].astype(float)
 assert len(p)==int(r['triangles'])
 pairs=Counter((tuple(a),tuple(b))for t in p for a,b in zip(t,np.roll(t,1,axis=0)))
 assert all(v==1 and pairs[y,x]==1 for (x,y),v in pairs.items())
 x,y,X,Y=map(float,r['xy_minmax_mm'].split())
 assert abs(min(x,y,256-X,256-Y)-.5-float(r['edge_after_half_mm']))<.002
print('STL matched, seconds grams minimum reported edge',sum(int(q['seconds'])for q in rows),sum(float(q['total_g'])for q in rows),min(float(q['edge_after_half_mm'])for q in rows))
occ=[k for r in table('orders')for k in r['geometry'].split('|')if k!='none']
changed=z.read('core24.txt').decode().splitlines()+z.read('shield.txt').decode().splitlines()
print('Order status',Counter(r['canonical']for r in table('orders')),len(occ),len(set(occ)),set(occ)^set(changed))
assert len(occ)==len(set(occ))==52 and set(occ)==set(changed)
base=check(root.parent/'SPARK-R49-independent-review/inputs/SPARK-1-S45-review.zip','1001bca6d9ec6d71f0aad27d09a0d36cc2be63f5812d411d5cbbf3d59cc34851')
pos=list(csv.DictReader(io.StringIO(zipfile.ZipFile(io.BytesIO(base)).read('studies/s45/results/sequence.csv').decode())))
print('Original shift positions',len(pos))
V=asm('joint')
baseline=asm('L23-draft')
print('Retained IDs',len(set(V)-set(changed)),len(set(V)-set(changed)-set(baseline)))
assert all(max(abs(x-y)for x,y in zip(box(V[n]),box(baseline[n])))<1e-4 for n in set(V)-set(changed))
keep=index({k:V[k]for k in changed if k not in ('crown',) and not k.startswith('J24_door') and not(k.startswith('J24_M4') and k.endswith(('_2','_3')))})
nn=0;bad=[]
for row in pos:
 k=row['moving'];d=float(row['shift_mm'])
 if not k.endswith(('_L','_R')):continue
 nn+=1
 q=V[k].translate((0,d,0)if k.endswith('_L')else (d if 'front'in k else -d,0,0))
 h=hits(q,keep)
 if h:bad.append((k,d,h))
print('Only updated portion of S45 before shoulder comparison',nn,len(keep),'moving occurrences vs changed items, blocked',len(bad),bad[:4])

