"""Access probes. Head translation and bit approach are separate tests."""
import re
import numpy as np
import cadquery as cq
from common import extent

# Outer diameter of a straight stem. Neither grip nor socket engagement is modeled.
# Keys are nominal smooth shank diameters measured on the public solids.
STEM = {2.5: 2.4, 3: 3, 4: 4, 5: 5, 6: 6, 8: 7}


def family(k):
    if re.match(r"G28_(?:[SEW]_(?:case|out)\d+|R_(?:cup\d+|web-?1_-?\d+))$", k):
        return "arm"
    if re.match(r"G(?:25|30)_[LR]_(?:fore|aft)_M[68]_\d$", k):
        return "wheel"
    if re.match(r"T(?:26|28|29)_.*M\d+x\d+_", k):
        return "tray"
    if k.startswith("A32_M5_"):
        return "root"
    return None


def probe(q):
    faces = [f for f in q.Faces() if f.geomType() == "CYLINDER"]
    # The longest cylinder on the selected screw is its smooth shank.
    shaft = max(faces, key=lambda f: max(extent(f)[3:] - extent(f)[:3]))
    cyl = shaft._geomAdaptor().Cylinder()
    ax = np.argmax(np.abs(cyl.Axis().Direction().Coord()))
    b, u = extent(q), extent(shaft)
    lo, hi = b[:3], b[3:]
    r = round(cyl.Radius(), 5)
    out = np.zeros(3)
    out[ax] = 1 if hi[ax] - u[ax + 3] > u[ax] - lo[ax] else -1
    h = max(hi[ax] - u[ax + 3], u[ax] - lo[ax])
    start = (lo + hi) / 2
    start[ax] = hi[ax] if out[ax] > 0 else lo[ax]
    length = hi[ax] - lo[ax]
    radius = max(np.delete(hi - lo, ax)) / 2
    assert h > 1 and radius > r
    bit = cq.Solid.makeCylinder(STEM[2*r] / 2, 100, tuple(start), tuple(out))
    # Sweep only the new volume encountered. The shank stays inside the initial
    # shaft/head trace. Include the entire head, even the hex recess and cones.
    # Translate until the tip clears the original head plane by 2 mm.
    head = cq.Solid.makeCylinder(radius, length + 2, tuple(start), tuple(out))
    # Large end disc swept from the head face out is exact externally for
    # cylindrical heads. Recess and countersink details are deliberately ignored.
    return start, out, bit, head, h, radius, length, r


def precursors(k):
    """Parts excluded for that single access check, never a release to remove."""
    if k.startswith("G28_"):
        yield "V25_"
        yield "G2_panel_1_-1"
        yield "G2_panel_-1_-1"
        if "_case" in k:
            yield "G28_U_channel"
            yield "G28_P_output"
    elif k.startswith("T28_M6"):
        yield "T28_keeper_"
        yield "T28_M4"
    elif k.startswith("T29_M"):
        yield "T8_U0_front_"
        if k.startswith("T29_M5"):
            yield "T29_cover_"
            yield "T29_M4"
    elif k.startswith("T26_"):
        yield "T8_U0_front_"
        # Project the two detached tray groups in transfer.py. These three
        # raw paths remain obstructed if checked only on a skinned-down robot.
        if k.startswith("T26_keeper"):
            yield "T29_yoke"
        if k.startswith("T26_root"):
            yield "C30_post_R1"
    elif k.startswith("G25_"):
        yield "D24_exclusion"


def run(scene):
    rows, gauges = [], {}
    for k, q in scene.parts.items():
        group = family(k)
        if not group:
            continue
        p, d, bit, head, h, radius, length, r = probe(q)
        blockers = [scene.hits(t, k) for t in (bit, head)]
        tail = cq.Solid.makeCylinder(STEM[2*r]/2, length + 2, tuple(p+100*d), tuple(d))
        overlaps = scene.hits(tail, k)
        folded = sorted(set(blockers[0]) | set(blockers[1]) | set(overlaps))
        omit = tuple(precursors(k))
        after = [name for name in folded if not name.startswith(omit)]
        rows.append(dict(part=k, family=group, head_xyz=" ".join(f"{x:.5f}" for x in p),
                         outward=" ".join(str(int(x)) for x in d),
                         shank_d=2*r, head_d=round(2*radius, 5), head_h=round(h, 5),
                         overall=round(length, 5), stem_d=STEM[2*r],
                         driver=" ".join(blockers[0]), withdrawal=" ".join(blockers[1]),
                         extended_stem=" ".join(overlaps), blockers=" ".join(folded),
                         after_staging=" ".join(after)))
        gauges[k] = (bit, head, tail)
    for family_name in sorted({r["family"] for r in rows}):
        a = [r for r in rows if r["family"] == family_name]
        print(family_name, len(a), *(sum(bool(r[n]) for r in a)
              for n in ("driver", "withdrawal", "extended_stem", "blockers", "after_staging")), flush=True)
    return rows, gauges
