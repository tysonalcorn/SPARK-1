# SPDX-License-Identifier: MIT
"""Matched-coordinate mechanical exchange for external inspection. No CAD simplification or STEP placement offsets."""
from common import *
import gc,sys
D=load(Path('collar/draft.zip').read_bytes())
visibility={}
for row in read((out/'L23-visibility.csv').read_bytes()):
 assert visibility.setdefault(row['body'],row['removable'])==row['removable']
assert set(D)-set(visibility)=={'1654-D24_exclusion','1704-S25_dummy'}
F=Path('exchange');F.mkdir(exist_ok=True)
def part(k,q):
 z=bbox(q)[5]
 name='skin' if visibility[k]=='1' else 'core'
 return name+'-'+('top' if z>=875 else 'mid' if z>410 else 'low')
chunks={}
for k,v in D.items():
 if k in visibility:chunks.setdefault(part(k,v),[]).append(k)
data=[]
for name,keys in sorted(chunks.items()):
 dest=F/(name+'.step')
 if '--write' in sys.argv:cq.exporters.export(cq.Compound.makeCompound([D[k]for k in keys]),str(dest))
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
assert len(data)==2011

