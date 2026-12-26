# SPDX-License-Identifier: MIT
"""Cross-check the exact G45 lower study under L23 using only the frozen ID sets. No production interfaces."""
from common import *
import sys
z=frozen(sys.argv[1],'da3f706ebae9e1cf98c349aaa32c97afa5fd4eb3ab9d8dd4dc1f4633a0428136')
p='studies/g45/results/'
f=z.read(p+'pod.csv');g=z.read(p+'pod.brep')
assert hashlib.sha256(f).hexdigest()=='d0e32db7a2b8a66650b89b5043d8a335d217a34f7c4869e8db20401575ae913d'
assert hashlib.sha256(g).hexdigest()=='968d4cdea187f3be78e4271b1a9322b2bda207959f2b6117599938e4a10f0c35'
D=load(Path('collar/draft.zip').read_bytes())
K={r['id'] for r in read((out/'scope.csv').read_bytes()) if r['option']=='G45' and r['status']=='retire'}
W={'G45_'+r['id']:q for r,q in zip(read(f),cq.Shape.importBrep(io.BytesIO(g)).Solids(),strict=True)}
assert K.issubset(D) and len(K)==140 and len(W)==50 and not set(D)&set(W)
H={k:q for k,q in D.items() if k not in K}|W
assert len(H)==1923
assert not verify(H,W,'cross-option')
wr('cross-order','id source',[[k,'G45' if k in W else 'L23-body']for k in H])
assert sorted(read((out/'G45-eval.csv').read_bytes()),key=str)==sorted(read((out/'cross-option.csv').read_bytes()),key=str)
wr('cross-lift','z parts checked external_hits isolated_seam_hits group_seam_hits release',[[v for v in r.values()]for r in read(z.read(p+'collar_lift.csv'))])
print(len(H),'separate lower comparison only, no brake or mounting approval')
