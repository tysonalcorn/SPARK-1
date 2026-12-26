# SPDX-License-Identifier: MIT
"""Direct render cache builder. Run from s47 in a trusted scratch folder. Do not open untrusted pickle files."""
from common import *
import numpy as np,pickle,sys
from collections import defaultdict
p=Path('../../work/frames')
p.mkdir(exist_ok=True,parents=True)
if '--record' in sys.argv:
 seen=defaultdict(int);records=[]
 old=defaultdict(list)
 for r in read(Path('parts/prior.csv').read_bytes()):old[r['id']].append(r)
 with open(p/'alt.bin','rb')as f:
  while True:
   try:k,g,h,s,v,i=pickle.load(f)
   except EOFError:break
   x=seen[k];seen[k]+=1
   region=old[k][x]['region']if len(old[k])>1 else k
   records.append([k,region,g,h,s,len(i)])
 assert len(seen)==2111
 wr('narrow-surfaces','id region stage removable shader triangles',records)
else:
 F=load(Path('parts/finish.zip').read_bytes())
 for tag,cache,prefix in [('S47-narrow','alt','narrow-'),('S47','scene','')]:
  D=load((out/(tag+'.zip')).read_bytes())
  rows=read((out/(prefix+'surfaces.csv')).read_bytes())
  with open(p/(cache+'.bin'),'wb')as f:
   for r in rows:
    k=r['id'];reg=r['region'];t=F[reg] if reg in F and norm(reg)!=k else D[k]
    v,i=t.tessellate(.06,.105)
    pickle.dump((k,r['stage'],int(r['removable']),r['shader'],np.array([j.toTuple()for j in v],dtype='f'),np.array(i,dtype='i')),f,protocol=4)
  print(cache,len(D),len(rows))
