# SPDX-License-Identifier: MIT
"""Optional provenance check. Use only with the exact standalone research input."""
import cadquery as cq
import zipfile, hashlib, io, sys
from pathlib import Path
if not __debug__:raise RuntimeError('Assertions required')
def digest(b):return hashlib.sha256(b).hexdigest()
source=Path(sys.argv[1]).read_bytes()
assert digest(source)=='83c2c620e81a7a170ef48d0d4492978db6c03a4f52c264fe70c2b8382823d711'
with zipfile.ZipFile(io.BytesIO(source))as z:
    data=z.read('studies/l54/upper53.zip')
assert digest(data)=='faaa4802ba29218b70c010ebf8afb697bd53eedb74b3bfca9169b10bdec2c3b7'
with zipfile.ZipFile(io.BytesIO(data))as z:
    order=z.read('order.txt').decode().splitlines()
    shapes=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
assert len(order)==len(shapes)==577
ids=['H12_M3_7_1','rail51_-1']
idx=[order.index(k)for k in ids]
assert idx==[543,575]
pair=cq.Compound.makeCompound([shapes[j]for j in idx])
assert len(pair.Solids())==2 and pair.isValid()
out=io.BytesIO()
pair.exportBrep(out)
source_pair=out.getvalue()
assert source_pair==Path(__file__).with_name('contact54.brep').read_bytes()
print('Verified ordered, unmodified pair',*ids,digest(source_pair))
