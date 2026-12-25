"""Detached tray groups. Rigid envelopes only. No fixture or support capacity."""
import numpy as np
import cadquery as cq
from common import Scene, collision

AXIAL = 200
LIFT = 40


def sets(parts):
    moving = {k for k in parts if k.startswith("T26_") or k in ("T29_yoke", "TR_pan")}
    tie = {k for k in moving if k.startswith("T26_tie")}
    foot = {k for k in moving if k.startswith(("T26_root", "T26_beam")) or k == "T29_yoke"}
    top = moving - foot - tie
    omit = {k for k in parts if k.startswith("T28_") and not k.startswith("T28_beam")}
    assert (len(moving), len(foot), len(top), len(tie), len(omit)) == (32, 7, 21, 4, 10)
    return moving, foot, top, tie, omit


def run(scene, probes):
    moving, foot, top, tie, omit = sets(scene.parts)
    fixed = set(scene.parts) - moving - omit
    rows = []
    # Only the four sleeve contacts may have intersecting translation boxes.
    # Yoke entry is straight along the sleeves' own axes. Bound the entire
    # overlapping axial interval by a continuous solid cylinder at each bore.
    solids = scene.parts
    z = {k: b for k, b in zip(scene.names, scene.bb, strict=True)}
    def interval(k, obstacles, travel):
        names = sorted(obstacles)
        bounds = np.stack([z[t] for t in names])
        b = z[k]
        sep = np.maximum(bounds[:, :3] - b[3:] - travel, b[:3] - bounds[:, 3:])
        gap = np.linalg.norm(np.maximum(sep, 0), axis=1)
        j = np.argmin(gap)
        return names[j], float(gap[j]), np.min(np.max(sep, axis=1))
    for k in sorted(moving):
        exclude = {f"T28_beam{i}" for i in range(4)} if k == "T29_yoke" else set()
        close, gap, _ = interval(k, fixed-exclude, [AXIAL,0,0])
        assert gap > 2.31, (k, close, gap)
        group = "top" if k in top else "foot" if k in foot else "ties"
        vertical = ""
        if k in top:
            near, _, spare = interval(k, foot, [0,0,LIFT])
            # A shared boundary is allowed where the two stages seat.
            assert spare >= -1.e-5, (k, near, spare)
            vertical = round(spare, 5) or 0
        rows.append(dict(part=k, group=group, paired_boxes=len(fixed-exclude),
                         closest=close, box_gap_mm=round(gap, 5), vertical_bound_mm=vertical))
    # X154..172 is the entire nominal overlap, the yoke starts at X154.
    for y in (-57, -29, 29, 57):
        # 8.419 tests a cylinder 0.001 mm below the modeled 8.420 radius.
        gauge = cq.Solid.makeCylinder(8.419,18,(154,y,453),(1,0,0))
        assert collision(gauge, solids["T29_yoke"]) < 1.e-6
        reject = cq.Solid.makeCylinder(8.421,18,(154,y,453),(1,0,0))
        assert collision(reject, solids["T29_yoke"]) > .1
    for group in (foot, top, moving):
        # Driver and withdrawal envelope in the isolated stage, displaced
        # forward. Include all installed stationary neighbors as obstructions.
        offset = (AXIAL, 0, LIFT if group == top else 0)
        stage = {k:solids[k] for k in fixed}
        stage.update({k:solids[k].translate(offset) for k in group})
        if group == top:
            stage.update({k:solids[k].translate((AXIAL,0,0)) for k in foot})
        state = Scene(stage, z, fixed)
        for k in sorted(tie if group == moving else group):
            if k in probes:
                for gauge in probes[k]:
                    hits = state.hits(gauge.translate(offset), k)
                    assert not hits, (k, hits)
    return rows
