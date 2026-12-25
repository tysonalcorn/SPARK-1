"""T8 removable screw keeper. Rigid geometry for inspection only, dimensions in mm."""
from pathlib import Path
import io
import csv
import zipfile
import hashlib
from math import sin, cos, radians, pi
from itertools import product, combinations

import cadquery as cq

D = Path(__file__).resolve().parent
NATIVE = D.parent / "native" / "C7B.zip"
cq.Shape._bool_op.__defaults__ = (False,)


def read(path, tag):
    with zipfile.ZipFile(path) as z:
        names = z.read(tag + ".txt").decode().splitlines()
        solids = cq.Shape.importBrep(io.BytesIO(z.read(tag + ".brep"))).Solids()
        return dict(zip(names, solids, strict=True))


def emit(path, rows):
    with (D / path).open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def bounds(q):
    b = q.BoundingBox()
    return tuple(getattr(b, t + u) for u in ("min", "max") for t in "xyz")


def overlap(b, c):
    return all(min(b[i+3], c[i+3]) > max(b[i], c[i]) + 1e-6 for i in range(3))


def volume(q):
    return sum(abs(t.Volume()) for t in q.Solids())


def world(q):
    return q.rotate((0, 0, 0), (0, 0, 1), 46).translate((0, 0, 1040.7))


def local(q):
    return q.translate((0, 0, -1040.7)).rotate((0, 0, 0), (0, 0, 1), -46)


def write(z, tag, table):
    data = io.BytesIO()
    group = cq.Compound.makeCompound([world(q) for q in table.values()])
    group.exportBrep(data)
    unpack = cq.Shape.importBrep(io.BytesIO(data.getvalue())).Solids()
    for a, b in zip(group.Solids(), unpack, strict=True):
        assert b.isValid()
        assert max(abs(i-j) for i, j in zip(bounds(a), bounds(b))) < 0.002
    z.writestr(zipfile.ZipInfo(tag + ".brep"), data.getvalue(), compress_type=8)
    z.writestr(zipfile.ZipInfo(tag + ".txt"), "\n".join(table), compress_type=8)


def slide(q, x):
    return q.translate((x, 0, 0))


def spin(q, d):
    return q.rotate((0, 0, 0), (1, 0, 0), d)


def box(x, X, y, Y, z, Z):
    return cq.Solid.makeBox(X-x, Y-y, Z-z, (x, y, z))


def cx(r, a, b, v=0, w=0):
    return cq.Solid.makeCylinder(r, b-a, (a, v, w), (1, 0, 0))


def cz(r, z, Z, x=196.10):
    return cq.Solid.makeCylinder(r, Z-z, (x, 0, z))


def uv(r, d):
    return r*cos(radians(d)), r*sin(radians(d))


def sector(r, R, x, X, d, e):
    mid = (d+e)/2
    return (cq.Workplane("YZ", origin=(x, 0, 0)).moveTo(*uv(r, d))
            .lineTo(*uv(R, d)).threePointArc(uv(R, mid), uv(R, e))
            .lineTo(*uv(r, e)).threePointArc(uv(r, mid), uv(r, d))
            .close().extrude(X-x).val())


def arc(r, h, x, X, d, e):
    ends = [cx(h, x, X, *uv(r, a)) for a in (d, e)]
    return sector(r-h, r+h, x, X, d, e).fuse(*ends).clean()


def socket_x(r, x, X, v, w):
    return cq.Workplane("YZ", origin=(x, v, w)).polygon(6, 2*r/cos(pi/6)).extrude(X-x).val()


assert hashlib.sha256(NATIVE.read_bytes()).hexdigest() == "54aa30e19a6a482e8130e9a4d947024d43d628b8a648c4d77877c128c44a7867"
delta = {k: local(q) for k, q in read(NATIVE, "delta").items()}
receiver = {k: q for k, q in delta.items() if "insert" in k or "panel" in k}
badge = {k: q for k, q in delta.items() if k not in receiver}
assert (len(receiver), len(badge)) == (5, 10)

# +U is outward. Gate capture face is 1.25 above the seated screw's bearing face.
CATCH, RISE, TURN = 1.60, 4.25, 15
F, B = 172.55, 173.25
stops = [45 + 90*i for i in range(4)]
core = cx(12.4, 172, 178).fuse(cx(14.55, 172, 172.40)).clean()
core = core.cut(box(171, 173.35, -10.8, 10.8, -8.3, 8.3))
body = cx(25.5, 178, 184.8)
ears = [(-24.5, -20.4), (-10.6, 10.6), (20.4, 24.5)]
lid = cx(25.5, 184.8, 189.8).fuse(
    *[box(189.8, 199.9, -4.4, 4.4, a, b) for a, b in ears]).clean()
lid = lid.cut(cz(1.68, -30, 30))
gate = cx(19.52, F, B).cut(cx(12.75, 172, 175))

for d in stops:
    v, w = uv(17.2, d)
    # Full through-entry to the outer radius avoids a paper-thin rim.
    mouth = cx(2.36, 172, 175, v, w).fuse(
        spin(box(172, 175, 17.2, 21, -2.36, 2.36), d)).clean()
    gate = gate.cut(mouth).cut(arc(17.2, 1.32, 172, 175, d-TURN, d))
    body = body.cut(cx(2.45, 177, 180.4, v, w)).cut(cx(1.35, 180, 186, v, w))
    lid = lid.cut(cx(1.35, 184, 191, v, w))

posts = {}
for i, d in enumerate((180, 0)):
    v, w = uv(13.5, d)
    core = core.cut(cx(1.43, 171, 180, v, w))
    gate = gate.cut(arc(13.5, 1.60, 172, 175, d-TURN, d))
    body = body.cut(cx(1.4, 177, 180, v, w)).cut(cx(2.4, 179.2, 186, v, w))
    lid = lid.cut(cx(1.35, 184, 191, v, w))
    posts[f"C7_M2x10_{i}"] = cx(1, 169.2, 179.2, v, w).fuse(
        cx(1.90, 179.2, 181.2, v, w)).cut(socket_x(.75, 180.2, 182, v, w))

# Both tabs span the lock path even at full opening.
for d in (90, 270):
    tab = sector(14.1, 19.25, F+.3, 202.0-RISE, d-27.5, d+4.5)
    tab = tab.cut(spin(cz(1.70, -24, 24, x=196.1-RISE), -TURN))
    gate = gate.fuse(tab).clean()
    slot = sector(13.75, 19.65, 177, 192, d-28.5, d+20.5)
    body = body.cut(slot)
    lid = lid.cut(slot)

ties = {}
for i, (v, w) in enumerate(product((-7.5, 7.5), (-6.5, 6.5))):
    core = core.cut(cx(1.25, 173.8, 179, v, w))
    body = body.cut(cx(1.50, 177, 186, v, w))
    lid = lid.cut(cx(1.50, 184, 191, v, w)).cut(cx(2.55, 186.4, 191, v, w))
    ties[f"T8_tie_{i}"] = cx(1.25, 174.4, 186.4, v, w).fuse(
        cx(2.25, 186.4, 188.9, v, w)).cut(socket_x(1, 187.6, 190, v, w))
fixed = {"T8_core": core, "T8_body": body, "T8_lid": lid} | ties
bolt = cz(1.5, -24.5, 30.5).fuse(cz(2.75, -27.5, -24.5)).cut(
    cq.Workplane("XY", origin=(196.1, 0, -28)).polygon(6, 2.5/cos(pi/6)).extrude(2).val())
nut = cq.Workplane("XY", origin=(196.1, 0, 24.5)).polygon(
    6, 5.5/cos(pi/6)).extrude(4).val().cut(cz(1.50, 23, 30))
pin = {"T8_cross": bolt, "T8_nut": nut}


def state(angle=0, rise=0, screw=0, lock=False, travel=0):
    q = {k: slide(t, screw) if "M2x8" in k else t for k, t in badge.items()}
    q.update(posts | fixed | {"T8_gate": slide(spin(gate, angle), rise)})
    if lock:
        q.update(pin)
    return {k: slide(t, travel) for k, t in q.items()}


if __name__ == "__main__":
    parked = state(TURN, RISE, 5.6, True)
    tool = {k: q for k, q in parked.items() if k not in badge}
    assert len(tool) == 12
    assert all(len(q.Solids()) == 1 and q.isValid() for q in tool.values())
    parts = []
    for k, q in tool.items():
        mat, density = ("6061-T6", .00270) if k in ("T8_core", "T8_lid", "T8_body") else (
            ("17-4 PH", .00780) if k == "T8_gate" else ("A2 gauge", .008))
        parts.append(dict(id=k, material=mat, mm3=round(volume(q), 6), g=round(volume(q)*density, 6)))
    emit("tool.csv", parts)
    print("offboard mass g", sum(a["g"] for a in parts))
    with zipfile.ZipFile(D/"T8.zip", "w") as z:
        for tag, q in [("open", state()), ("caught", state(TURN, 0, CATCH)),
                       ("park", parked), ("out100", state(TURN, RISE, 5.6, True, 100)),
                       ("tool", tool), ("receiver", receiver)]:
            write(z, tag, q)
            print(tag, len(q))
