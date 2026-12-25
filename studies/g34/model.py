"""Shared S30 input and digital interference checks, millimetres and grams."""
from pathlib import Path
import csv
import hashlib
import io
import zipfile
import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __debug__:
    raise RuntimeError("Run with assertions enabled")
cq.Shape._bool_op.__defaults__ = (False,)  # serial Boolean operations, CadQuery 2.7
PINS = {
    "assembly.zip": "ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc",
    "parts.csv": "a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50",
}


def load():
    d = ROOT / "cad"
    for name, expected in PINS.items():
        assert hashlib.sha256((d / name).read_bytes()).hexdigest() == expected
    with zipfile.ZipFile(d / "assembly.zip") as z:
        data = cq.Shape.importBrep(io.BytesIO(z.read("assembly.brep"))).Solids()
    with (d / "parts.csv").open() as src:
        rows = list(csv.DictReader(src))
    parts = {}
    for row, body in zip(rows, data, strict=True):
        assert int(row["position"]) == len(parts) + 1
        parts[row["id"]] = body
    assert len(parts) == 2033
    return parts


def save(path, rows):
    with path.open("w", newline="") as src:
        out = csv.DictWriter(src, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def single(q):
    sols = q.Solids()
    assert len(sols) == 1 and sols[0].isValid()
    return sols[0]


def extent(q):
    b = q.BoundingBox()
    return np.array([b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax])


def collision(a, b):
    return sum(abs(t.Volume()) for t in a.intersect(b).Solids())


class Scene:
    def __init__(self, parts, known=None, static=()):
        self.parts = parts
        self.names = list(parts)
        self.bb = np.stack([known[k] if k in static else extent(parts[k]) for k in self.names])

    def hits(self, q, exclude=None):
        b = extent(q)
        take = np.all(self.bb[:, 3:] > b[:3] + 1e-6, axis=1)
        take &= np.all(self.bb[:, :3] < b[3:] - 1e-6, axis=1)
        result = {}
        for index in np.flatnonzero(take):
            k = self.names[index]
            if k == exclude:
                continue
            v = collision(q, self.parts[k])
            if v > 1e-5:
                result[k] = round(v, 6)
        return result

from math import radians, sin, cos, atan2, hypot, degrees
data=list(csv.DictReader((ROOT/"cad"/"parts.csv").read_text().splitlines()))
bounds={r["id"]:np.fromstring(r["bounds_mm"],sep=" ")for r in data}
assert len(bounds)==2033
axle=np.array([-8.,0.])
S=np.array([-12.6,930.])
E=np.array([-145.7247524,644.5130471])
W=np.array([154.6416122,697.4757413])
G=np.mean([bounds[k][[0,2]]+bounds[k][[3,5]] for k in ("H27_finger1","H27_finger-1")],axis=0)/2


def angle(v):
    return degrees(atan2(v[1],v[0]))


def uv(deg):
    return np.array([cos(radians(deg)),sin(radians(deg))])


def rot(deg):
    c,s=uv(deg)
    return np.array([[c,-s],[s,c]])


def box(lo,hi):
    return cq.Solid.makeBox(*(np.array(hi)-lo),tuple(lo))


def around(q, pivot, deg, point):
    x,z=pivot
    dx,dz=point-pivot
    return q.rotate((x,0,z),(x,-1,z),deg).translate((dx,0,dz))


def group(k):
    if k.endswith("_gauge_moving"):
        return "hand" if k.startswith("G28_W") else "upper"
    if k.startswith(("G28_U_channel","V25_","G28_S_out","G28_E_out")):
        return "upper"
    if k.startswith(("G28_F_yoke","G28_E_case","G28_W_case","G28_E_gauge","G28_W_gauge")):
        return "fore"
    if k.startswith(("G28_P_output","G28_W_out","G23_bridge","G23_palm","H27_finger")):
        return "hand"
    return "fixed"
