# SPDX-License-Identifier: MIT
"""Read only. Pass the exact G67 and EE69 reviews in that order. CadQuery 2.7."""
from pathlib import Path
import csv, hashlib, io, sys, zipfile
import cadquery as cq
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone


def archive(path, expected):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == expected
    return zipfile.ZipFile(path)


g = archive(sys.argv[1], '929b18bc974aecb1b9f11104fda59315fe57389516239d13ccdfd71545bd72e6')
e = archive(sys.argv[2], '2520a95ea32bef8c345a2d69f24347ec41d51a2f2686041e0e93f5b031a8b3b4')
res, ee = 'studies/g67/results/', 'hardware/electrical/ee69/'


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
def sleeve(e,mm):
    return solids(e,ee+'tables/'+mm+'.csv',ee+mm+'.step',12 if mm=='lateBend' else 86)
def solid(s):
    b=s.BoundingBox()
    return s,[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
with zipfile.ZipFile(io.BytesIO(g.read(res+'G67.zip')))as z:
    ids=z.read('order.txt').decode().splitlines()
    parts=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
assert len(parts)==len(set(ids))==len(ids)==2395
keep={k:solid(p) for k,p in zip(ids,parts) if not k.startswith('Pclip')and k not in {'D58_base','D58_pack','strap0','strap1'}}
lo={k:v for k,v in keep.items()if v[1][2]<260}
print(len(parts),'frozen G67 solids',len(lo),'included according to EE69 selection')
loom=sleeve(e,'lateBend')
deck=sleeve(e,'rack16')
print('adjusted loom vs retained low frame')
hits=compare(loom,lo)
print('external support vs low frame and loom')
compare(deck,lo|loom)
import math
a=math.radians(.5)
l,w,h=154.5,83.,46.5
l,w=l+w*a,w+l*a
l,h=l+h*a,h+l*a
w,h=w+h*a,h+w*a
for height in (15,16,17):
    b=cq.Workplane('XY').box(500+2*l+4,2*w+4,2*h+4).translate((-263.5,0,103.5+height)).val()
    print('enlarged tray gauge at',height)
    compare({'gauge':solid(b)},lo|loom)
