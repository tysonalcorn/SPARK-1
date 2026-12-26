# SPDX-License-Identifier: MIT
"""L23 service collar comparison only. Reuse freshly generated S45 scene.bin, never a downloaded cache."""
from common import *
import sys,pickle,numpy as np,ast
w=Path('../../work');p=Path(sys.argv[1]);(w/'narrow').mkdir(exist_ok=True)
def check(path,h):
 b=(p/path).read_bytes()
 assert hashlib.sha256(b).hexdigest()==h,path
 return b
A=load(check('draft.zip','276931907bfc182dcfb18a54746f8bdf16283ee8863d16480d5de245a939583e'))
B=load(check('finish.zip','3c0d8e9ef77891a53841ada552a319d69489d1eb0cac730548b44c29092c6833'))
old={r['id']for r in read((out/'index.csv').read_bytes())}
Z={k.split('__')[0] for k in B}
assert len(A)==2013 and len(B)==92
kept=set(A)&old-Z-{'1654-D24_exclusion','1704-S25_dummy'}
F=read(check('S45-visibility.csv','65fb6c0903da03d4ac5caa6969844c859c3f8f22bdab7b29b51cf5f3bca4272f'))
rows=[];ids=set()
with (w/'narrow/scene.bin').open('wb')as f,(w/'scene.bin').open('rb')as inp:
 for i in read((out/'render.csv').read_bytes()):
  data=pickle.load(inp);k=i['body']
  if k not in kept:continue
  assert len(data[-1])==int(i['triangles'])
  pickle.dump(data,f,protocol=4);ids.add(k);rows.append([k,i['region'],i['removable'],i['finish'],i['triangles']])
 for entry in F:
  k=entry['root']
  if k in kept or k not in A:continue
  for region,h,s in ast.literal_eval(entry['view']):
   if k in ('1654-D24_exclusion','1704-S25_dummy'):continue
   shape=B[region]if region!=k else A[k]
   v,i=shape.tessellate(.08,.1)
   pickle.dump((h,s,np.array([t.toTuple()for t in v],'f'),np.array(i,'i')),f,protocol=4)
   rows.append([k,region,int(h),s,len(i)]);ids.add(k)
assert len(ids)==2011,(len(ids),set(A)-ids)
wr('L23-visibility','body region removable finish triangles',rows)
print(len(A),len(ids),len(kept),len(rows))

