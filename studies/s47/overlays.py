# SPDX-License-Identifier: MIT
"""Combine the alternatives separately. Preserve negative tests and order."""
from common import *
D=load((out/'S47.zip').read_bytes())
old=read(Path('parts/cart_mass.csv').read_bytes())
for r in old:
 if r['id'].startswith('D'):D.pop(r['id'])
K=load((out/'EE48-moved-key.zip').read_bytes())
Q=load((out/'EE48-cover.zip').read_bytes())
D.update(K)
D.update(Q)
print(len(D),len(K),len(Q),flush=True)
assert len(D)==2163
save(out/'S47-wide-D52.zip',D)
R=load((out/'S47-wide-D52.zip').read_bytes())
assert list(R)==list(D)
for tag,overlay in [('D52-trial',dict(K,**Q)),('T8-bridge-trial',dict(load((out/'bridge-test.zip').read_bytes()),**load((out/'side-release-study.zip').read_bytes())))]:
 path='exchange/'+tag+'.step'
 cq.exporters.export(cq.Compound.makeCompound(list(overlay.values())),path)
 s=cq.importers.importStep(path).val().Solids()
 assert len(s)==len(overlay)
 rows=[]
 for a,b in zip(overlay,s,strict=True):
  x=overlay[a]
  e=max(abs(i-j) for i,j in zip(bbox(x),bbox(b)))
  v=abs(x.Volume()-b.Volume())/x.Volume()
  rows.append([a,x.isValid(),b.isValid(),e,v,0])
 wr(tag+'-exchange','id brep step bounds_error_mm relative_error release',rows)
 print(tag,len(rows),max(i[3] for i in rows),max(i[4] for i in rows),flush=True)
 assert all(i[1]and i[2] and i[3]<.002 and i[4]<.0002 for i in rows)

