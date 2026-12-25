# SPDX-License-Identifier: MIT
"""Fixed-base parked S30 tray alternatives and a flat pull-leaf obstruction.

No physical service, powered stow or passage qualification. Fixture-only
comparison with positive support for frame, tray, sleeves and small parts.
Units are mm, degrees and cubic mm. Retain all routed cable and hand shapes.
"""
import csv
import math
import cadquery as cq


def run(parts, out):
    """Write the evidence table and return all IDs absent in the bare-mount case."""
    if not __debug__:
        raise RuntimeError("Use enabled assertions")
    assert len(parts) == 2033
    cassette = {k for k in parts if k.startswith("T26_") or k in ("TR_pan", "T29_yoke")}
    interface = {k for k in parts if k.startswith("T28_")}
    sleeves = {k for k in interface if k.startswith("T28_beam")}
    omitted = cassette | interface
    fixed = set(parts) - omitted
    assert (len(cassette), len(interface), len(sleeves), len(fixed)) == (32, 14, 4, 1987)
    assert {"T29_frame", "TR_hatch", "S25_line", "S25_sleeve", "H27_finger1"} <= fixed
    box = {k: v.BoundingBox() for k, v in parts.items()}
    rows = []

    def add(test, part, obstacle="", unit="", value=None, lower=None, volume=None, note=""):
        def fmt(x):
            return "" if x is None else round(x, 8)
        rows.append(dict(test=test, part=part, obstacle=obstacle, unit=unit,
                         probe=fmt(value), lower_bound=fmt(lower),
                         overlap_mm3=fmt(volume), note=note))

    def common(a, b):
        return sum(abs(v.Volume()) for v in a.intersect(b).Solids())

    # Negative motion about +Y raises the forward edge. Axis chosen at rear
    # yoke face and bore elevation. No such pivot exists on the parked model.
    def raised(k, angle):
        return parts[k].rotate((154, 0, 453), (154, 1, 453), -angle)

    yoke = parts["T29_yoke"]
    hatch = parts["TR_hatch"]
    for k in sorted(interface):
        assert common(yoke, parts[k]) < 1e-5
        v = common(raised("T29_yoke", .01), parts[k])
        assert v > .001
        add("bolted_raise", "T29_yoke", k, "deg", .01, 0, v)
        if k in sleeves:
            v = common(yoke.translate((-.01, 0, 0)), parts[k])
            assert v > 1.43
            add("bolted_aft", "T29_yoke", k, "mm", .01, 0, v)

    # Remove T28 virtually. X separation gives a conservative lower bound
    # for this pair even before testing the transformed solids for overlap.
    gap = box["T29_yoke"].xmin - box["TR_hatch"].xmax
    assert abs(gap - 2.32) < 1e-5
    tilt = math.degrees(math.asin(gap / (box["T29_yoke"].zmax - 453)))
    for tag, q, unit, lo, hi in (
            ("unbolted_aft", yoke.translate((-2.33, 0, 0)), "mm", gap, 2.33),
            ("unbolted_raise", raised("T29_yoke", 10.10), "deg", tilt, 10.10)):
        v = common(q, hatch)
        assert v > .00001 and hi > lo
        add(tag, "T29_yoke", "TR_hatch", unit, hi, lo, v, "Pairwise bound only")
    for k in ("H27_finger1", "S25_dummy", "S25_sleeve", "T8_U0_front_R"):
        v = common(raised("TR_pan", 60), parts[k])
        assert v > 1
        add("raise_conflict", "TR_pan", k, "deg", 60, volume=v,
            note="Counterfactual pose beyond first obstruction")

    # Detached bench sequence. M4 screws release keepers. Capture all loose
    # parts, including the sleeves independently, before the M6 bolts leave.
    # These are inventory groups, not a validated extraction procedure.
    for k in sorted(omitted):
        if k in cassette:
            group = "04_cassette"
        elif k in sleeves:
            group = "05_loose_sleeve"
        elif k.startswith("T28_M6"):
            group = "03_long_screw"
        elif k.startswith("T28_keeper"):
            group = "02_keeper"
        else:
            assert k.startswith("T28_M4")
            group = "01_keeper_screw"
        add("omit", k, note=group)

    # Check nominal +X sleeve exit after the 32-body group is clear.
    # Continuous OD envelope from X90 through X262, plus 0.001 radial.
    for i, y in enumerate((-57, -29, 29, 57)):
        name = f"T28_beam{i}"
        b = box[name]
        assert max(abs(b.xmin-90), abs(b.xmax-172), abs(b.ymin-y+8.4),
                   abs(b.ymax-y-8.4), abs(b.zmin-444.6), abs(b.zmax-461.4)) < 1e-5
        tool = cq.Solid.makeCylinder(8.401, 172, (90, y, 453), (1, 0, 0))
        for k in sorted(fixed):
            a = box[k]
            if (a.xmin > 262 or a.xmax < 90 or a.ymin > y+8.401 or
                    a.ymax < y-8.401 or a.zmin > 461.401 or a.zmax < 444.599):
                continue
            assert common(tool, parts[k]) < 1e-5, (name, k)
        margin = tool.distance(hatch)
        assert abs(margin-1.099) < 1e-5
        add("sleeve_exit", name, "TR_hatch", "mm", 90, volume=0,
            note=f"Hatch gap {margin:.3f} with expanded OD. Rear edge X180 at end. Independent capture required.")
    for k in ("T28_M6x100_0", "T28_keeper_R", "T28_M4x16_R448", "T28_beam0",
              "H8_R0_hand_M4", "H8_L0_hand_M4", "T29_frame"):
        add("x_vs_hatch", k, "TR_hatch", "mm", box[k].xmax-box["TR_hatch"].xmax,
            note="Removed" if k in omitted else "Retained")

    # Flat 900 x 40 x 2100 leaf. No jamb, hardware, seal or base motion.
    # For angle a in [0, 90), a point must satisfy both tests to be inside:
    # x >= 450 - 900 sin(a), and (x-450)cos(a) + (587-y)sin(a) >= 0.
    # The maximum X and minimum Y of each CAD bound relax these conditions.
    leaf = cq.Solid.makeBox(40, 900, 2100, (450, -313, 0))

    def earliest(k):
        b = box[k]
        dx = 450 - b.xmax
        assert 0 < dx < 900 and b.ymin < 587
        return math.degrees(max(math.asin(dx / 900), math.atan2(dx, 587-b.ymin)))

    def hit(k, angle):
        return common(parts[k], leaf.rotate((450, 587, 0), (450, 587, 1), -angle))

    for tag, names, expect, upper in (
            ("installed", set(parts), "TR_pan", 6.508),
            ("bare_mount", fixed, "W9_R_nose_crown", 9.642)):
        first, second = sorted(names, key=lambda k: (earliest(k), k))[:2]
        lo = earliest(first)
        assert first == expect and lo < upper < earliest(second)
        v = hit(first, upper)
        assert v > 1e-5
        add(tag, first, "leaf", "deg", upper, lo, v,
            f"{len(names)} solids. Next possible {second} at or after {earliest(second):.6f} deg")
    for k in ("TR_pan", "W9_R_nose_crown", "W9_R_nose_door"):
        v = hit(k, 10)
        assert v > 1
        add("leaf_witness", k, "leaf", "deg", 10, earliest(k), v,
            "Removed" if k in omitted else "Retained")
    with (out/"stow.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return omitted
