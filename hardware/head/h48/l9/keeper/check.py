"""Check L8 T8 lock alignment against native solids. No controller or machine calls."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import product
from math import asin, atan2, degrees, hypot, radians, sin
from pathlib import Path
from zipfile import ZipFile
import csv

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

HERE = Path(__file__).resolve().parent
T8 = HERE.parents[1] / "l8/service/T8.zip"
PIN = "8d6e50030fc3a345f59bc96ddb217335e014275880cd2c1920e2b922c596ba77"
cq.Shape._bool_op.__defaults__ = (False,)
EPS = 1e-5  # mm^3 for overlap tests
if not __debug__:
    raise RuntimeError("Use Python with assertions enabled")


def load(z, pose):
    ids = z.read(pose + ".txt").decode().splitlines()
    solids = cq.Shape.importBrep(BytesIO(z.read(pose + ".brep"))).Solids()
    return {k: q.translate((0, 0, -1040.7)).rotate((0, 0, 0), (0, 0, 1), -46)
            for k, q in zip(ids, solids, strict=True)}


def cylinders(q, axis):
    for f in q.Faces():
        if f.geomType() != "CYLINDER":
            continue
        cyl = BRepAdaptor_Surface(f.wrapped).Cylinder()
        n = cyl.Axis().Direction().Coord()
        if abs(n[axis]) > .9:
            c = cyl.Axis().Location().Coord()
            yield round(cyl.Radius(), 6), c, n, f.BoundingBox()


def overlap(a, b):
    return sum(abs(s.Volume()) for s in a.intersect(b).Solids())


def check_table(name, data, update):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    path = HERE / name
    if update:
        path.write_bytes(buf.getvalue().encode())
    # Printed common volumes are rounded to five decimals.
    assert path.read_bytes() == buf.getvalue().encode(), name


def stack(lo, hi, label):
    # L8 limits in micrometres, with the loaded positioning range isolated.
    bounds = [(7900, 8000), (4950, 5050), (0, 50), (1550, 1650), (0, 600),
              (1200, 1300), (-50, 50), (8350, 8450), (1800, 2000), (lo, hi)]
    samples = []
    for l, t, mouth, catch, loss, face, load, roof, cap, rise in product(*bounds):
        floor = face + rise + load
        ceiling = roof - cap
        samples.append(dict(catch_full=l-t-mouth-catch-loss, turn_gap=catch-face-load,
                            tip_setback=floor-l+t, guided=l-ceiling, freedom=ceiling-floor,
                            head_floor=floor, head_ceiling=ceiling,
                            pose_5600_gap=5600-floor, check_5850_gap=5850-floor,
                            check_6000_top=ceiling-6000))
    assert len(samples) == 1024
    return [dict(screen=label, metric=k, min_um=min(s[k] for s in samples),
                 max_um=max(s[k] for s in samples), corners=len(samples)) for k in samples[0]]


def main(update):
    assert sha256(T8.read_bytes()).hexdigest() == PIN
    with ZipFile(T8) as z:
        start, caught, park, out = (load(z, key) for key in ("open", "caught", "park", "out100"))
    assert len(start) == len(caught) == 20 and len(park) == len(out) == 22
    gate, lid, bolt, body = [park["T8_"+s] for s in ("gate", "lid", "cross", "body")]
    origin_gate = start["T8_gate"]
    tabs, guides = list(cylinders(gate, 2)), list(cylinders(lid, 2))
    initial = list(cylinders(origin_gate, 2))
    assert len(tabs) == len(initial) == 2 and len(guides) == 3
    pin_radius, center, _, pin = min(cylinders(bolt, 2), key=lambda a: a[0])
    assert {r for r, _, _, _ in tabs} == {1.7} and pin_radius == 1.5
    assert {r for r, _, _, _ in guides} == {1.68}
    assert all(abs(x[0]-center[0]) < 1e-5 and abs(x[1]) < 1e-5
               and abs(n[2]-1) < 1e-5 for r, x, n, b in tabs+guides)
    datum = round(center[0]-initial[0][1][0], 6)
    n = initial[0][2]
    turn = round(degrees(atan2(n[1], n[2])), 6)
    assert datum == 4.25 and turn == 15
    assert abs(center[0]-196.1) < 1e-5
    assert abs(pin.zmin+24.5) < 1e-5 and abs(pin.zmax-30.5) < 1e-5
    positive = max(b.zmin for r, x, n, b in tabs)
    assert pin.zmax - 18 < positive
    assert abs(positive-13.99714) < 1e-4
    R = round(max(b.zmax for r, x, n, b in tabs), 4)
    assert R == 19.25
    fixed = guides[0][0] - pin_radius
    free = tabs[0][0] - pin_radius
    print(f"Five guides, fixed/tab radial gaps {fixed:.2f}/{free:.2f} mm")
    print(f"Centered tangencies {datum-free:.2f} to {datum+free:.2f} mm")
    print(f"Ideal floating tangencies {datum-free-fixed:.2f} to {datum+free+fixed:.2f} mm")
    print(f"Zero-offset conservative half-angle {degrees(asin(free/R)):.5f} deg")
    reserve = free - hypot(.060, R*sin(radians(.2))) - .080
    assert reserve > .029 and fixed - .080 >= .099
    print(f"Loaded box lower bound after assumed radial errors {reserve:.5f} mm")

    # Test a range of offsets using the actual rigid cap, lid and gate geometry.
    # The small-diameter negative control is deliberately only a cylinder.
    trials = [
        ("nominal", 4.25, 15., 0., 1.5, False),
        ("low", 3.75, 15., 0., 1.5, True),
        ("low_fixed_limit", 3.75, 15., -.18, 1.5, True),
        ("undersize_probe", 3.75, 15., 0., 1.15, False),
        ("low_tangent", 4.05, 15., 0., 1.5, False),
        ("high_tangent", 4.45, 15., 0., 1.5, False),
        ("high", 4.50, 15., 0., 1.5, True),
        ("high_float", 4.50, 15., .115, 1.5, False),
        ("pin_shift", 4.25, 15., .25, 1.5, True),
        ("underturn", 4.25, 14., 0., 1.5, True),
        ("overturn", 4.25, 16., 0., 1.5, True),
    ] + [("box", h, a, 0., 1.5, False) for h, a in product((4.19, 4.31), (14.8, 15.2))]
    checks = []
    for name, rise, angle, shift, radius, block in trials:
        g = origin_gate.rotate((0, 0, 0), (1, 0, 0), angle).translate((rise, 0, 0))
        p = (bolt if radius == pin_radius else
             cq.Solid.makeCylinder(radius, 55, (196.1, 0, -24.5))).translate((shift, 0, 0))
        fg, gg = overlap(lid, p), overlap(g, p)
        assert (max(fg, gg) > EPS) == block, (name, fg, gg)
        # All W coordinates in either tab are within the outer radius.
        bound = 1.70-radius-hypot(rise-datum-shift, R*sin(radians(angle-turn)))
        lid_gap = 1.68-radius-abs(shift)
        if name == "box":
            assert min(bound, lid_gap) >= reserve+.080-1e-6
        checks.append(dict(case=name, rise_mm=rise, angle_deg=angle, pin_U_shift_mm=shift,
                           pin_d_mm=2*radius, lid_gap_mm=round(lid_gap, 5) or 0.,
                           tab_bound_mm=round(bound, 5) or 0., lid_common_mm3=round(fg, 5),
                           gate_common_mm3=round(gg, 5), pin_obstructed=int(block)))
    check_table("alignment.csv", checks, update)
    print(f"{len(checks)} pin comparisons, {sum(r['pin_obstructed'] for r in checks)} blocked")

    # Check all four stored heads. The sample pose has only .10 mm gate gap.
    heads = [k for k in park if "M2x8" in k]
    assert len(heads) == 4
    inward = []
    for key in heads:
        q = park[key]
        x0 = start[key].BoundingBox().xmin
        assert abs(q.BoundingBox().xmin-x0-5.6) < 1e-5
        assert abs(out[key].BoundingBox().xmin-x0-105.6) < 1e-5
        assert abs(caught[key].BoundingBox().xmin-x0-1.60) < 1e-5
        assert abs(q.distance(gate)-.10) < 1e-5
        assert abs(q.distance(body)-.55) < .001  # smallest distance can be radial
        inward.append(overlap(q.translate((-.20, 0, 0)), gate))
    assert min(inward) > .40
    print(f"Four heads, inward .20 mm, minimum overlap {min(inward):.5f} mm^3")

    # Check the locked gate and the two limiting head offsets independently.
    for rise, angle in product((4.19, 4.31), (14.8, 15.2)):
        g = origin_gate.rotate((0, 0, 0), (1, 0, 0), angle).translate((rise, 0, 0))
        for q in (body, lid):
            assert overlap(g, q) <= EPS
        for lift in (5.85, 6.00):
            for key in heads:
                q = start[key].translate((lift, 0, 0))
                assert overlap(q, g) <= EPS and overlap(q, body) <= EPS

    # With the shank removed there is no assured angular interlock.
    # Four static samples are intentionally a counterexample, not a path proof.
    pairs = 0
    for angle in (15, 10, 5, 0):
        g = gate.rotate((0, 0, 0), (1, 0, 0), angle-turn)
        for key, piece in park.items():
            if key in ("T8_gate", "T8_cross", "T8_nut"):
                continue
            if g.BoundingBox().xmax <= piece.BoundingBox().xmin or g.BoundingBox().xmin >= piece.BoundingBox().xmax:
                continue
            pairs += 1
            assert overlap(g, piece) <= EPS
        assert (overlap(g, bolt) > EPS) == (angle != 15)
    print(f"Four open-return samples, {pairs} axial candidates with the bolt and nut omitted.")

    # Compare three axial screens. Only the last includes the proposed angle budget.
    limits = (stack(3750, 4500, "travel") + stack(4050, 4450, "center_tangencies")
              + stack(4190, 4310, "loaded_box"))
    old = {r['metric']: r['min_um'] for r in limits if r['screen'] == 'travel'}
    new = {r['metric']: r['min_um'] for r in limits if r['screen'] == 'loaded_box'}
    assert (old['tip_setback'], old['guided'], old['freedom']) == (1850, 1250, 500)
    assert (new['tip_setback'], new['guided'], new['freedom']) == (2290, 1250, 690)
    assert (new['pose_5600_gap'], new['check_5850_gap'], new['check_6000_top']) == (-60, 190, 350)
    assert (new['catch_full'], new['turn_gap']) == (550, 200)
    check_table("stack.csv", limits, update)
    print("Three 1024-corner screens agree. No physical release.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Replace the two local tables.")
    main(parser.parse_args().write)
