# SPDX-License-Identifier: MIT
"""Parked arm geometry witnesses. All distances in mm, all volumes in mm³.

These are individual displaced screw positions, not full assembly trajectories.
A contact graph can expose missing retention geometry but cannot measure strength.
"""

from math import isclose


def _moves():
    # Signed global Y displacement, then the expected overlap with the blocker.
    for group, start, dy, blocker, volumes in (
        ("S", 7, -15.0, "G28_U_channel", (18.069128, 27.518454, 24.944837)),
        ("E", 0, -8.0, "G28_U_channel", (5.280432, 27.518454)),
        ("W", 0, -2.25, "G28_P_output",
         (0.414650,) * 5 + (15.550264, 15.550264, 2.715307)),
    ):
        for index, volume in enumerate(volumes, start):
            yield f"G28_{group}_case{index:02}", blocker, dy, volume

    for side, height, dy, volume in (
        (-1, -28, 24.0, 41.382787),
        (-1, 20, 25.0, 33.943097),
        (1, -28, 20.0, 47.210311),
        (1, 20, 21.0, 37.053226),
    ):
        yield f"G28_R_web{side}_{height}", f"G2_panel_{side}_-1", dy, volume


def _neighbors(parts, bounds, name):
    """Use bounding boxes to prune only. Confirm contact on the original solids."""
    tol = 0.001
    b = bounds[name]
    for other, a in bounds.items():
        if other == name:
            continue
        if (a.xmin > b.xmax + tol or b.xmin > a.xmax + tol or
                a.ymin > b.ymax + tol or b.ymin > a.ymax + tol or
                a.zmin > b.zmax + tol or b.zmin > a.zmax + tol):
            continue
        if parts[name].distance(parts[other]) <= tol:
            yield other


def run(parts):
    """Check the complete parked model and return uniform rows for a CSV."""
    if not __debug__:
        raise RuntimeError("Enable Python assertions for these checks.")
    assert len(parts) == 2033, "The contact inventory needs the full parked model."
    rows = []

    def record(kind, name, other, dy, expected):
        a = parts[name].translate((0, dy, 0)) if dy else parts[name]
        b = parts[other]
        gap = a.distance(b)
        volume = a.intersect(b).Volume()
        assert gap <= 0.001, (name, other, dy, gap)
        tolerance = 0.001 if dy else 0.000001
        assert isclose(volume, expected, abs_tol=tolerance), (name, other, dy, volume)
        rows.append(dict(kind=kind, part=name, counterpart=other, dy_mm=round(dy, 5),
                         gap_mm=round(gap, 5), overlap_mm3=round(volume, 5)))

    for screw, blocker, dy, expected in _moves():
        assert parts[screw].intersect(parts[blocker]).Volume() < 1e-6, screw
        record("withdrawal", screw, blocker, dy, expected)
    assert len(rows) == 17

    # Check the complete neighbor list. No separate modeled fastener crosses
    # the hand interfaces or bridges either web to the tie in this revision.
    bounds = {name: solid.BoundingBox() for name, solid in parts.items()}
    neighbors = {
        "G23_bridge": {"G28_P_output", "G23_palm"},
        "G23_palm": {"G23_bridge", "H27_finger-1", "H27_finger1"},
        "H27_finger-1": {"G23_palm"},
        "H27_finger1": {"G23_palm"},
    }
    for side in (-1, 1):
        web = f"G28_R_web{side}"
        screws = {f"{web}_-28", f"{web}_20"}
        neighbors[web] = screws | {"G23_tie", "G28_R_ring"}
        for screw in screws:
            # Even the nearest point of these screws is 33 mm shy of the tie.
            offset = bounds["G23_tie"].ymin - bounds[screw].ymax
            assert isclose(offset, 33.0, abs_tol=0.001), (screw, offset)
        record("root_contact", web, "G23_tie", 0.0, 0.0)

    for name, expected in neighbors.items():
        found = set(_neighbors(parts, bounds, name))
        assert found == expected, (name, found ^ expected)
    for block in ("G23_bridge", "G23_palm"):
        assert len(parts[block].Faces()) == 6
        assert all(face.geomType() == "PLANE" for face in parts[block].Faces())
    for name, other in (("G23_bridge", "G28_P_output"), ("G23_palm", "G23_bridge"),
                        ("H27_finger-1", "G23_palm"), ("H27_finger1", "G23_palm")):
        record("hand_contact", name, other, 0.0, 0.0)
    return rows
