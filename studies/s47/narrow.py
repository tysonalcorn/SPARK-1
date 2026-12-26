# SPDX-License-Identifier: MIT
"""Primary S47 envelope. Use only the 90 mm shoulder and collar from G47 plus shared trim and C47-D."""
from base47 import *
import numpy as np,pickle,sys
N=load((Path('parts/narrow-source.zip')).read_bytes())
H=install(N)
dims=read(Path('parts/mass90.csv').read_bytes())
for r in dims:
 if float(r['kg'])<0:del H[r['id']]
for k in ('Lgland','Rgland'):del H[k]
S=load((out/'S47.zip').read_bytes())
J={r['id']:S[r['id']]for r in dims if float(r['kg'])>0}
W=load(Path('cable/overlay.zip').read_bytes())
J.update(W)
J['S46_return']=S['S46_return']
getpanels=get('stationary');J.update(getpanels)
H.update(J)
assert len(H)==2113,len(H)
save(out/'S47-narrow.zip',H)
F={**J,**{k:v for k,v in H.items()if k.endswith(('mates','loom')) or k[1:].startswith('flag')}}
wr('narrow-patch','ordinal id changes',[[i,k,'add or replace']for i,k in enumerate(F)])
print(len(H),len(F),'narrow assembled',flush=True)
# Neutral STEP groups, no auxiliary solid imports needed.
if '--mesh'in sys.argv:
 file=Path('../../work/frames')
 with open(file/'source.bin','rb')as f,open(file/'alt.bin','wb')as g:
  seen=set()
  while True:
   try:k,b,h,s,v,i=pickle.load(f)
   except EOFError:break
   if k not in H or k in F:continue
   pickle.dump((k,b,h,s,v,i),g,protocol=4);seen.add(k)
  for k,t in F.items():
   s='+536D89';h=0
   if k.startswith('G46_'):s='+153055'
   if k.startswith('C47_'):s='+DA7122'if ('cap'in k or 'ferrule'in k)else'+3D5873'
   if k.endswith('loom')or k[1:].startswith('flag'):s='+E6721C'
   if k.endswith('guard'):s='+D1DCDE'
   if k=='S46_return':h=1;s='+loop46'
   if k in getpanels:h=1;s='+neck46'if k.endswith('_panel')else'+384963'
   v,i=t.tessellate(.06,.105)
   pickle.dump((k,'skin'if h else'core',h,s,np.array([q.toTuple()for q in v],dtype='f'),np.array(i,dtype='i')),g,protocol=4);seen.add(k)
  print('omit only',set(H)-seen,flush=True)
  assert set(H)-seen=={'D24_exclusion','S25_dummy'}
  wr('narrow-display','id drawn',[[k,int(k in seen)]for k in H])
if '--check'in sys.argv:
 assert not verify(H,F,'narrow-check')
if '--export'in sys.argv:
 pr={r['id']:int(r['removable'])for r in read(Path('parts/prior.csv').read_bytes())}
 groups={}
 for k,t in H.items():
  if k in ('D24_exclusion','S25_dummy'):continue
  skin=(k in getpanels or k.startswith('W9_')or pr.get(k,0))
  z=bbox(t)[-1]
  tag=('narrow-skin' if skin else 'narrow-core')+'-'+('lower' if z<520 else 'arm' if z<883 else 'crown')
  groups.setdefault(tag,[]).append(k)
 tally=[]
 for g,keys in sorted(groups.items()):
  file=Path('exchange')/(g+'.step')
  cq.exporters.export(cq.Compound.makeCompound([H[k]for k in keys]),str(file))
  M=cq.importers.importStep(str(file)).val().Solids()
  for idx,(k,m)in enumerate(zip(keys,M,strict=True)):
   q=H[k];tally.append([file.name,idx,k,q.isValid(),m.isValid(),max(abs(a-b)for a,b in zip(bbox(q),bbox(m))),abs(m.Volume()-q.Volume())/max(1,q.Volume())])
  print(g,len(keys),flush=True)
  wr('narrow-exchange','module zero_based body native_valid step_valid bounds_delta_mm volume_relative',tally)
 assert len(tally)==2111

