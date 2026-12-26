# SPDX-License-Identifier: MIT
"""Interface check only. Compare actual S47 narrow skin against G48 replacement geometry."""
from core import *
b=(home/'input'/'S47-narrow.zip').read_bytes()
assert sha256(b).hexdigest()=='98eaa3168f8279a20d068a747f8696c7256e8a1817c3ca65cd68586d25fd1476'
w=zipfile.ZipFile(io.BytesIO(b))
v=dict(zip(w.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(w.read('assembly.brep'))).Solids(),strict=True))
shared=bounds('vehicle')
sk={k:t for k,t in v.items() if k.startswith(('W9_','cowl_','bumper_','R9_','S46_','H9_','V25_'))}
item=read_gauge('installed')|read_gauge('keeper')
cache=[dims(q)for q in item.values()]
skin=[]
for k,t in sk.items():
    b=dims(t)
    near=sum(bb(b,r)for r in cache) if b[2]<482 else 0
    skin.append(dict(id=k,shared_name=int(k in shared),bounds=ext(t),candidates=near))
save('skin_names',skin)
records=[]
compare('nose and crown',item,sk,records)
if records:save('skin_pairs',records)
print('S47 counts',len(v),len(set(v)&set(shared)),len(sk))
