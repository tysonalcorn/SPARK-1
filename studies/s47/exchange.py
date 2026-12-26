# SPDX-License-Identifier: MIT
"""Six common-origin neutral STEP exchanges. All bodies retained except two named analysis solids."""
from assembly import *
import gc,sys
D=load((out/'S47.zip').read_bytes())
old={r['id']:int(r['removable'])for r in read(Path('parts/prior.csv').read_bytes())}
def panel(k):
 return old.get(k,int(k in [i['id'] for i in read(Path('parts/head.csv').read_bytes())if i['action']=='insert'] or k.endswith(('_cowl','_cover')) or k=='shield' or k.startswith(('Dlid_M4','Ulid_M4','front8','front-')) or k.startswith('AMrisers')and '_M4_'in k))
chunks={}
for k,q in D.items():
 if k in ['D24_exclusion','S25_dummy']:continue
 z=bbox(q)[5]
 name=('skin'if panel(k)else'core')+'-'+('low' if z<=410 else 'mid' if z<875 else 'high')
 chunks.setdefault(name,[]).append(k)
data=[]
for name,keys in sorted(chunks.items()):
 dest=Path('exchange')/(name+'.step')
 if '--write'in sys.argv:cq.exporters.export(cq.Compound.makeCompound([D[k]for k in keys]),str(dest))
 group=cq.importers.importStep(str(dest)).val().Solids()
 tally=[]
 for n,(k,v)in enumerate(zip(keys,group,strict=True)):
  q=D[k]
  err=max(abs(a-b)for a,b in zip(bbox(v),bbox(q)))
  ev=abs(q.Volume()-v.Volume())/max(1,abs(q.Volume()))
  tally.append([dest.name,n,k,q.isValid(),v.isValid(),err,ev])
 print(name,len(keys),sum(not r[3] for r in tally),sum(not r[4]for r in tally),max(r[5]for r in tally),max(r[6]for r in tally),flush=True)
 data.extend(tally)
 wr('exchange','module zero_based body native_valid step_valid bounds_delta_mm volume_relative',data)
 del group,tally
 gc.collect()
assert len(data)==2160

