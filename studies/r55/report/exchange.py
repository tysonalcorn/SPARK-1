"""Archive-only S50 readback, requires original S50. No CAD export."""
from mount import *
from collections import defaultdict
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
def bbox(q):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(q.wrapped,b,False,False);return b.Get()
S=Path('../S50/studies/s50')
t=cad(S/'out/S50A.zip')
fx=defaultdict(list)
for r in rows(S/'out/readback.csv'):fx[r['group']].append(r)
assert len(t)==2345
keys=set()
for label,records in fx.items():
 solids=cq.importers.importStep(str(S/'exchange'/(label+'.step'))).val().Solids()
 d=e=0.
 for q,r in zip(solids,records,strict=True):
  k=r['id'];assert k not in keys and q.isValid();keys.add(k)
  d=max(d,max(abs(x-y)for x,y in zip(bbox(q),bbox(t[k]))))
  e=max(e,abs(q.Volume()-t[k].Volume())/max(1.e-8,t[k].Volume()))
 print(label,len(solids),'max xyz mm, relative volume error',format(d,'.6g'),format(e,'.6g'))
assert t.keys()==keys
print('all valid',len(keys))
