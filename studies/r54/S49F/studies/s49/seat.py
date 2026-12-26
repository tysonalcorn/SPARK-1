# SPDX-License-Identifier: MIT
"""Replace yaw entirely in parked S49F. Reuse only the unchanged four STEP modules."""
from geom import *
import pickle,sys,numpy as np
from pathlib import Path
remove={r['part']for r in csvin(p/'head/delta.csv')if r['action']=='remove'}
N=load((p/'head/inert.zip').read_bytes())
if '--scene' in sys.argv:
 v=Path('../../work/frames')
 with (v/'scene.bin').open('rb') as f,(v/'alt.bin').open('wb')as a:
  rec=set()
  while 1:
   try:t=pickle.load(f)
   except EOFError:break
   if t[0]not in remove:pickle.dump(t,a,protocol=4);rec.add(t[0])
  for k,q in N.items():
   xyz,ix=q.tessellate(.055,.11)
   pickle.dump((k,'frame-head',0,'+147E8C' if k.startswith(('column','pipe'))else '+A4ABB2',np.array([tuple(j) for j in xyz],dtype='f'),np.array(ix,dtype='i')),a,protocol=4)
   rec.add(k)
 assert len(rec)==2206
 print('seat scene',len(rec),flush=True)
 sys.exit()
B=take('S49');assert remove<=B.keys()and len(remove)==44 and len(N)==48
D={k:q for k,q in B.items()if k not in remove};assert not set(D)&set(N)
D.update(N)
save(out/'S49F.zip',D)
ids=[r['id']for r in csvin(out/'body.csv')if r['id']not in remove]
assert list(D)==ids+list(N)
old={r['id']:r for r in csvin(out/'modules.csv')}
rows=[]
for k,t in D.items():
 if k in ('D24_exclusion','S25_dummy'):continue
 m=old[k]['module']if k in old else 'frame-head'
 rows.append([m,k,int(m.startswith('panels')),len(rows),0])
wr('installed','module id panel ordinal release',rows)
print('stored',len(D),flush=True)
tally=[[r[k]for k in ('module','zero_based','body','native_valid','step_valid','bounds_delta_mm','volume_relative')]for r in csvin(out/'exchange.csv')if r['module']not in ('frame-head.step','frame-body.step')]
for m in ('frame-head','frame-body'):
 names=[k for g,k,*_ in rows if g==m]
 file=Path('exchange/F-'+m+'.step')
 cq.exporters.export(cq.Compound.makeCompound([D[k]for k in names]),str(file))
 S=cq.importers.importStep(str(file)).val().Solids()
 for n,(k,q)in enumerate(zip(names,S,strict=True)):
  v=D[k];err=max(abs(i-j)for i,j in zip(box(v),box(q)))
  rel=abs(v.Volume()-q.Volume())/max(1,v.Volume())
  assert v.isValid() and q.isValid() and err<.005 and rel<.001,k
  tally.append([file.name,n,k,True,True,err,rel])
 print(m,len(S),flush=True)
assert len(tally)==2206
wr('installed-step','file ordinal id native_valid step_valid bounds_err_mm volume_rel',tally)
assert not verify(D,N,'head-installed')
print('seat',len(tally),flush=True)

