"""Rebuild STEP transfers for the eight parked modules in global coordinates.
Engineering review only. No hardware qualification implied.
"""
from pathlib import Path
import zipfile, csv, io, tempfile, sys
import cadquery as cq
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CAD = ROOT / 'cad'

def model():
    with zipfile.ZipFile(CAD/'assembly.zip') as bundle:
        shapes = cq.Shape.importBrep(io.BytesIO(bundle.read('assembly.brep'))).Solids()
    with (CAD/'parts.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(shapes) == 2033
    return rows, shapes

def check(rows, shapes):
    assert len(rows)==len(shapes)
    for row, q in zip(rows,shapes,strict=True):
        assert q.isValid(), row['id']
        b=q.BoundingBox()
        extents=[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
        diff=np.max(np.abs(np.array(extents)-np.fromstring(row['bounds_mm'],sep=' ')))
        dv=abs(q.Volume()-float(row['volume_mm3']))
        if diff>.05 or dv>max(.1,abs(float(row['volume_mm3']))*.001):
            print('Review numeric variation', row['id'], float(diff), dv, flush=True)

def export(target):
    rows, shapes = model()
    target.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        for module in sorted(set(r['module'] for r in rows)):
            pairs = [(r,q) for r,q in zip(rows,shapes,strict=True) if r['module']==module]
            group, part = zip(*pairs)
            path=Path(tmp)/(module+'.step')
            print(module, len(part), flush=True)
            cq.Compound.makeCompound(list(part)).exportStep(str(path))
            loaded=cq.importers.importStep(str(path)).solids().vals()
            check(group, loaded)
            with zipfile.ZipFile(target/(module+'.zip'),'w',zipfile.ZIP_DEFLATED) as archive:
                archive.write(path,arcname=path.name)

if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Usage: python tools/export.py OUTPUT_DIRECTORY')
    export(Path(sys.argv[1]))
