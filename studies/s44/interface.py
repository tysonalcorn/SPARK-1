# SPDX-License-Identifier: MIT
"""Optional parked cross-check against G44 draft. No installation or actuation."""
from base import *
p=Path(sys.argv[2])
for suffix,digest in [('csv','794fb79aeed97af50f2a9d1091bcb2cb8f540cef2e95318f0e189846bae3ad3c'),('brep','7a4e67e774a28f07ce8609180c0b52fb0cce40915ff3c04fd8206d486b6899f5')]:
    assert hashlib.sha256((p/('elbow.'+suffix)).read_bytes()).hexdigest()==digest
parts=read((p/'elbow.csv').read_bytes())
B=cq.Shape.importBrep(str(p/'elbow.brep')).Solids()
U={}
for a,v in zip(parts,B,strict=True):
    assert abs(v.Volume()-float(a['mm3']))<.05 and v.isValid()
    U[a['id']]=v
assert len(U)==32
with zipfile.ZipFile('results/S44-change.zip')as z:
    X=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
vals=[]
for k,q in X.items():
    h=hits(q,k,U,'G44 vs S44 only',vals)
    if h:print(k,h)
print(len(X),len(U),len(vals),sum(r['hit']for r in vals))
outcsv('G44-screen',vals)
