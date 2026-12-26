# SPDX-License-Identifier: MIT
"""Alternative interface checks only. Read three pinned in-progress project data files. No installed geometry is changed."""
from common import *
import sys
def data(path,digest):
 b=Path(path).read_bytes()
 assert hashlib.sha256(b).hexdigest()==digest,path
 return b
D=load((out/'joint.zip').read_bytes()); P=load((out/'panel.zip').read_bytes())
head=load(data(sys.argv[1],'276931907bfc182dcfb18a54746f8bdf16283ee8863d16480d5de245a939583e'))
pod=Path(sys.argv[2])
M=read(data(pod/'pod.csv','d0e32db7a2b8a66650b89b5043d8a335d217a34f7c4869e8db20401575ae913d'))
V=cq.Shape.importBrep(io.BytesIO(data(pod/'pod.brep','968d4cdea187f3be78e4271b1a9322b2bda207959f2b6117599938e4a10f0c35'))).Solids()
changes=[]
for k,s in head.items():
 if k not in D:continue
 v=D[k]
 gap=max(abs(a-b) for a,b in zip(bbox(s),bbox(v)));diff=abs(s.Volume()-v.Volume())
 if gap>.001 or diff>.001:changes.append([k,round(gap,6),round(diff,6)])
print('alt delta',len(head),len(head.keys()-D.keys()),len(D.keys()-head.keys()),len(changes),changes[:4],flush=True)
wr('L23-revisions','part bound_delta_mm volume_delta_mm3',changes)
J={k:q for k,q in head.items() if k not in D or k in [i[0] for i in changes]}
prior=[k for k in D if norm(k).startswith(('W45_','G25_','G30_','K29_'))]
H={k:v for k,v in D.items()if k not in prior}
W={}
for m,v in zip(M,V,strict=True):
 assert v.isValid() and max(abs(a-b)for a,b in zip(bbox(v),map(float,m['bounds'].split())))<.001
 W['G45_'+m['id']]=v
print('G45 incoming',len(W),'removed',len(prior),'distinct',len(H|W),flush=True)
verify(H|W,W,'G45-eval')
verify(head,J,'L23-eval')
wr('scope','option id status',[[label,k,state] for label,g,state in [('G45',prior,'retire'),('G45',W,'incoming'),('L23',sorted(D.keys()-head.keys()),'retire'),('L23',J,'new or modified')] for k in g])
