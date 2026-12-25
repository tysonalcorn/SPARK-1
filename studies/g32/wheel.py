# SPDX-License-Identifier: MIT
"""Static checks on the parked wheel and carrier solids.

The cylindrical fastener gauges have no threads. Overlap is an axial envelope
measurement only. The split shifts are deliberate challenges, not process
limits. None of these results qualify attachment, retention or loads.
"""

from math import isclose

from OCP.BRepAdaptor import BRepAdaptor_Surface


def _span(face, axis, sign):
    box = face.BoundingBox()
    limits = ((box.xmin, box.xmax), (box.ymin, box.ymax), (box.zmin, box.zmax))
    return sorted(sign * x for x in limits[axis])


def _cylinder(solid, axis, sign, radius, center=None):
    """Match the cylindrical face by radius, axial direction and cross-axis position."""
    hits = []
    for face in solid.Faces():
        if face.geomType() != "CYLINDER":
            continue
        cylinder = BRepAdaptor_Surface(face.wrapped).Cylinder()
        if abs(abs(cylinder.Axis().Direction().Coord()[axis]) - 1) > 1e-8:
            continue
        if abs(cylinder.Radius() - radius) > 1e-5:
            continue
        xy = tuple(x for i, x in enumerate(cylinder.Location().Coord()) if i != axis)
        if center is not None and max(abs(a - b) for a, b in zip(xy, center)) > 1e-5:
            continue
        hits.append((xy, *_span(face, axis, sign)))
    assert len(hits) == 1, (axis, radius, center, hits)
    return hits[0]


def _fastener(parts, name, carrier, receiver, m8, side_sign, record):
    if m8:
        # Inner face to outer face, mirrored about the centerline.
        axis, sign, radius, clearance, length, head_r = 1, side_sign, 4, 4.5, 20, 6.5
    else:
        axis, sign, radius, clearance, length, head_r = 2, 1, 3, 3.4, 30, 5
    center, seat, tip = _cylinder(parts[name], axis, sign, radius)
    _, _, head_end = _cylinder(parts[name], axis, sign, head_r, center)
    _, entry, exit_ = _cylinder(parts[carrier], axis, sign, clearance, center)
    _, start, bottom = _cylinder(parts[receiver], axis, sign, radius, center)
    assert abs(seat - head_end) < 1e-5 and abs(seat - entry) < 1e-5, name
    assert seat < exit_ <= start + 1e-5 and start < tip <= bottom + 1e-5, name
    record(name, carrier, "underhead_length", tip - seat, length)
    record(name, carrier, "clear_hole_length", exit_ - entry, 8 if m8 else 18)
    record(name, carrier, "radial_clearance", clearance - radius, 0.5 if m8 else 0.4)
    record(name, receiver, "gap_at_receiver", start - exit_, 0 if m8 else 0.25)
    record(name, receiver, "blind_depth", bottom - start, 12 if m8 else 14.75)
    record(name, receiver, "axial_overlap", tip - start, 12 if m8 else 11.75)
    record(name, receiver, "tip_reserve", bottom - tip, 0 if m8 else 3,
           result="zero_reserve" if m8 else "nominal")


def run(parts):
    """Return long-form CSV records for the public S30 baseline."""
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    rows = []

    def record(part, reference, test, value, expected, shift=0.0, unit="mm", result="nominal"):
        atol = 1e-4 if unit == "mm3" else 1e-5
        assert isclose(value, expected, abs_tol=atol), (part, test, shift, value, expected)
        rows.append(dict(part=part, reference=reference, test=test, inward_mm=round(shift, 5),
                         value=round(float(value), 5) or 0.0, unit=unit, result=result))

    for side, sign in (("L", 1), ("R", -1)):
        rail, face, pilot = f"K29_rail_{side}", f"G25_{side}_face", f"G25_{side}_pilot"
        for station in ("front", "back"):
            prefix = f"G25_{side}_{station}_"
            cartridge = prefix + "cartridge"
            for feature, gap in (("stem", 10), ("tool", 3)):
                part = prefix + feature
                record(part, cartridge, "cartridge_gap", parts[part].distance(parts[cartridge]),
                       gap, result="open_interface")

        # Both halves approach the wheel axis. Keep rail, wheel and screws fixed.
        # Check for carrier interference at both fasteners of both sizes.
        halves = {}
        for end, direction in (("fore", -1), ("aft", 1)):
            carrier = f"G30_{side}_{end}_carrier"
            screws = []
            for i in (0, 1):
                m8 = f"G25_{side}_{end}_M8_{i}"
                m6 = f"G30_{side}_{end}_M6_{i}"
                _fastener(parts, m8, carrier, face, True, sign, record)
                _fastener(parts, m6, carrier, rail, False, sign, record)
                screws.extend((m8, m6))
            halves[carrier] = (direction, screws)
            record(carrier, pilot, "radial_gap", parts[carrier].distance(parts[pilot]), 0.1)
        fore, aft = halves
        for shift, volume in ((0.0, 0.0), (0.10, 0.0), (0.12, 3.85712), (0.14, 10.164633)):
            moved = {key: parts[key].translate((direction * shift, 0, 0))
                     for key, (direction, _) in halves.items()}
            record(fore, aft, "split_gap", moved[fore].distance(moved[aft]),
                   0.30 - 2 * shift, shift)
            for key, half in moved.items():
                if shift == 0.10:
                    record(key, pilot, "pilot_contact", half.distance(parts[pilot]), 0,
                           shift, result="touch")
                record(key, pilot, "pilot_overlap", half.intersect(parts[pilot]).Volume(),
                       volume, shift, "mm3", "interference" if volume else "no_overlap")
                for other in [rail, *halves[key][1]]:
                    record(key, other, "mount_overlap", half.intersect(parts[other]).Volume(),
                           0, shift, "mm3", "no_overlap")
    assert len(rows) == 232, len(rows)
    return rows
