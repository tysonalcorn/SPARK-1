# SPDX-License-Identifier: MIT
"""Split comparison, not the reference. Use mesh.py first for the render cache."""
from splitfit import *
import pickle,numpy as np
T=load((p/'crowns.zip').read_bytes())
M={k:v for k,v in bridge('side_pack').items()if '_cover'not in k}
diff=M|T
assert len(diff)==48
if '--mesh'in sys.argv:
 folder=Path('../../work/frames')
 with open(folder/'scene.bin','rb')as a,open(folder/'alt.bin','wb')as f:
  seen=set()
  while True:
   try:k,g,h,s,v,i=pickle.load(a)
   except EOFError:break
   if k in diff:continue
   pickle.dump((k,g,h,s,v,i),f,protocol=4);seen.add(k)
  for k,t in diff.items():
   if k.endswith('_space'):continue
   if k.startswith('W9_'):h=1;s='+F4E9D5' if k.endswith('crown')else '+203e5e' if k.endswith('sweep')else '+E5671D'
   elif k.startswith('T8_'):h=1;s='+F4E9D5'
   else:h=0;s='+0D807C'if k.endswith('1290')else '+A2ADB9' if k.endswith('tray')else '+536D89'
   v,i=t.tessellate(.06,.105)
   pickle.dump((k,'pod'if h else'running',h,s,np.array([q.toTuple()for q in v],dtype='f'),np.array(i,dtype='i')),f,protocol=4)
   seen.add(k)
  assert len(seen)==2059,len(seen)
 print('render subset',len(seen),flush=True)
 sys.exit()

