# SPDX-License-Identifier: MIT
"""Read only. Pass the exact G67 and EE68 reviews in that order. CadQuery 2.7."""
from pathlib import Path
import csv, hashlib, io, sys, zipfile
import cadquery as cq
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone


def archive(path, expected):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == expected
    return zipfile.ZipFile(path)


g = archive(sys.argv[1], '929b18bc974aecb1b9f11104fda59315fe57389516239d13ccdfd71545bd72e6')
e = archive(sys.argv[2], 'f2251992230b8fb5c5ce4f36c1487ed61cd837287249bf69457e96f19405b890')
res, ee = 'studies/g67/results/', 'hardware/electrical/ee68/'


def solids(z, table, asset, count):
    rows = list(csv.DictReader(io.StringIO(z.read(table).decode())))
    if asset.endswith('.step'):
        reader = STEPControl_Reader()
        assert reader.ReadStream('check.step', io.BytesIO(z.read(asset))) == IFSelect_RetDone
        reader.TransferRoots()
        items = cq.Shape.cast(reader.OneShape()).Solids()
    else:
        items = cq.Shape.importBrep(io.BytesIO(z.read(asset))).Solids()
    assert len(rows) == len(items) == count
    out = {}
    for r, s in zip(rows, items):
        assert s.isValid()
        b = s.BoundingBox()
        coords = [b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax]
        target = list(map(float, (r.get('bounds') or r['bound']).split()))
        assert max(abs(x-y) for x, y in zip(target,coords)) < .001
        assert abs(s.Volume()-float(r.get('mm3') or r['volume'])) < .01
        out[r['id']] = s, coords
    print(asset, len(out), 'valid; bounds and volumes match')
    return out


def compare(a, b):
    hits = {}
    n = 0
    for k, (p, x) in a.items():
        for j, (q, y) in b.items():
            if any(max(x[i],y[i]) >= min(x[i+3],y[i+3]) for i in range(3)):
                continue
            n += 1
            v = sum(abs(r.Volume()) for r in p.intersect(q).Solids())
            if v > .00001:
                hits[k,j] = v
                print(k,j,round(v,6))
    print(n,'candidates',len(hits),'hits')
    return hits


cq.Shape._bool_op.__defaults__ = (False,)
for name, count in [('station',61),('RF',62)]:
    solids(g, res+name+'.csv', res+name+'.step',count)
c = solids(g,res+'candidate.csv',res+'candidate.brep',246)
for name in ['final_B','egress_B']:
    if name == 'final_B':
        assert g.read('studies/g67/basis/final_B.step') == e.read(ee+'final_B.step')
    route = solids(e,ee+'tables/'+name+'.csv',ee+name+'.step',16)
    hits = compare(route,c)
    assert len(hits) == (11 if name=='final_B' else 9)
    for k,j in [('LBm','LB_inboard'),('RBm','RB_inboard')]:
        p = route[k][0]
        q = c[j][0]
        point = (-178, 168.25 if k=='LBm' else -168.25, 36.5)
        assert p.isInside(point,1e-7) and q.isInside(point,1e-7)
        vertex = cq.Vertex.makeVertex(*point)
        cube = cq.Solid.makeBox(.2,.2,.2,tuple(v-.1 for v in point))
        distances = [min(face.distance(vertex) for face in shape.Faces()) for shape in (p,q)]
        checks = [cube.intersect(shape).Volume() for shape in (p,q)]
        print('point',point,'face distances',distances,'cube, mm3',checks)
        assert min(distances) > .174 and all(abs(v-.008)<1e-7 for v in checks)
        print('reversed',q.intersect(p).Volume(),'1 micron x-shift',q.intersect(p.translate((.001,0,0))).Volume())
