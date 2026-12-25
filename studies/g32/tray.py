"""Interchangeable fit study. Installed stack lengths do not change."""
import math
import cadquery as cq
from common import collision, single, extent

D = (1, 0, 0)
OD = 16.4
RING_OD = 11.0
RING_ID = 5.6


def blanks(parts):
    sub = {}
    for k, q in parts.items():
        if k.startswith("T28_beam"):
            outer, inner, length = OD, 10, 82
        elif k.startswith("T29_ring"):
            outer, inner, length = RING_OD, RING_ID, 2
        else:
            continue
        x, y, z, end, y2, z2 = extent(q)
        assert abs(end-x-length) < 1e-5
        xyz = tuple(round(t, 4) for t in (x, (y+y2)/2, (z+z2)/2))
        sub[k] = single(cq.Solid.makeCylinder(outer/2, length, xyz, D)
                        .cut(cq.Solid.makeCylinder(inner/2, length, xyz, D)))
    assert len(sub) == 8
    return sub


def run(parts, alt):
    out = []
    for name, model in (("parked", parts), ("fit", alt)):
        # Rotate only the yoke relative to all four seated, coaxial sleeves.
        for angle in (0, .021, -.021, .10, -.10, .20, -.20, .25, -.25):
            yoke = model["T29_yoke"].rotate((0, 0, 453), (1, 0, 453), angle)
            for i, y in enumerate((-57, -29, 29, 57)):
                k = f"T28_beam{i}"
                shift = 2 * abs(y) * math.sin(math.radians(abs(angle))/2)
                spare = 8.42 - (8.40 if name == "parked" else OD/2) - shift
                v = collision(model[k], yoke)
                assert (v > 1e-6) == (spare < 0), (name, k, angle, v, spare)
                out.append(dict(version=name, part=k, receiver="T29_yoke", roll_deg=angle,
                                offset_mm=round(shift, 6), spare_mm=round(spare, 6),
                                overlap_mm3=round(v, 7)))
        # A single relative offset represents washer and cover eccentricity.
        # The comparison does not assume that a ring can clear its shank at
        # every imposed offset. The last two are relative envelope challenges.
        for k, q in model.items():
            if not k.startswith("T29_ring"):
                continue
            side = k.split("_")[2][0]
            for dy in (0, .30, .40, 1.15, 1.35):
                cover = "T29_cover_" + side
                r = 6.5 if name == "parked" else RING_OD/2
                spare = 6.8-r-dy
                v = collision(q.translate((0, dy, 0)), model[cover])
                assert (v > 1e-6) == (spare < -1e-7)
                out.append(dict(version=name, part=k, receiver=cover, roll_deg=0,
                                offset_mm=dy, spare_mm=round(spare, 6),
                                overlap_mm3=round(v, 7)))
    return out
