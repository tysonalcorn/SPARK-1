"""Insert the exact replacement guard before dressing S45. Independently check all interface deltas."""
from neck import *
from pathlib import Path
import os
os.chdir('mix45');sys.path.insert(0,str(Path.cwd()))
import kit as k45
k45.out=Path('results');k45.wr.__globals__['out']=k45.out
D=unpack('arm')
old={k for k in D if retired(k)}
assert len(old)==68,len(old)
D={k:q for k,q in D.items() if k not in old}|unpack('../kit')
P=k45.dress(D)
N=P|k45.addons(D)
D.update(N)
print(len(D),len(P),len(N),flush=True)
export('../draft',D);export('../dress',P)
hits=[];summary=[]
for k,q in (N|unpack('../kit')).items():
 for j,v in D.items():
    if j==k or not overlap(bb(q),bb(v)):continue
    h=vol(q.intersect(v))
    summary.append(dict(source=k,obstacle=j,mm3=h,release=0))
    if h>1e-4:print('conflict',k,j,h);hits.append((k,j,h))
save('../draft-pairs',summary)
print('complete',len(summary),len(hits))
