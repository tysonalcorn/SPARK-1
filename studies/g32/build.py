"""Build the detached mechanical study, validate both CAD transfers and replay evidence."""
from pathlib import Path
import sys
import tempfile
import re
import io
import zipfile
import numpy as np
import cadquery as cq
from common import Scene, extent, load, save
import tie
import tray
import access
import wheel
import witness
import transfer


def metadata(src, changed):
    rows = []
    for k, q in changed.items():
        old = src[k].Volume() if k in src else 0
        density = 7.85 if k.startswith(("A32_", "T29_ring")) else 2.70
        rows.append(dict(id=k, kind="replace" if old else "add",
                         xyz_bounds=" ".join(f"{x:.4f}" for x in extent(q)),
                         source_volume=round(old, 5), new_volume=round(q.Volume(), 5),
                         density_g_cm3=density, delta_g=round((q.Volume()-old)*density/1000, 6)))
    return rows


def compare(gs, qs):
    for (k, q), other in zip(gs.items(), qs, strict=True):
        assert other.isValid(), k
        assert np.max(np.abs(extent(q)-extent(other))) < .002, k
        assert abs(q.Volume()-other.Volume()) < .01, k


def cad(gs, basename):
    """Preserve order, use fixed filename/date metadata, contain no process paths."""
    compound = cq.Compound.makeCompound(list(gs.values()))
    with tempfile.TemporaryDirectory() as tmp:
        fname = Path(tmp)/basename
        compound.exportStep(str(fname))
        step = re.sub(rb"FILE_NAME\(.*?\);", (f"FILE_NAME('{basename}','2026-01-01T00:00:00',"
                      "('SPARK-1'),('SPARK-1'),'Open CASCADE','CadQuery','');").encode(),
                      fname.read_bytes(), flags=re.S)
        assert f"FILE_NAME('{basename}'".encode() in step
        fname.write_bytes(step)
        compare(gs, cq.importers.importStep(str(fname)).val().Solids())
    f = io.BytesIO()
    compound.exportBrep(f)
    compare(gs, cq.Shape.importBrep(io.BytesIO(f.getvalue())).Solids())
    return step, f.getvalue()


def write_bundle(out, sub, gauges):
    # First file has substitutions only. Second contains simultaneous alternatives,
    # intentionally overlapping, indexed by probe family in the gauge register.
    study = cad(sub, 'interfaces.step')
    gauge = cad(gauges, 'gauges.step')
    with zipfile.ZipFile(out/"fit.zip", "w") as z:
        for k, v in (("interfaces.step", study[0]), ("interfaces.brep", study[1]),
                     ("gauges.step", gauge[0]), ("gauges.brep", gauge[1]),
                     ("interfaces.csv", (out/"interfaces.csv").read_bytes()),
                     ("gauges.csv", (out/"gauges.csv").read_bytes())):
            z.writestr(zipfile.ZipInfo(k), v, compress_type=zipfile.ZIP_DEFLATED)


def samples(gauges, parts):
    out = {}
    for key in ("G28_S_case08", "G28_E_case00", "G28_W_case00", "G28_R_web1_-28",
                "A32_M5_1_817", "T28_M6x100_0", "T26_keeper_M3x20_0_2",
                "T29_M5x60_R538", "G30_R_fore_M6_0", "G25_R_fore_M8_0"):
        for name, body in zip(("driver", "withdraw", "extended"), gauges[key], strict=True):
            out[key+"."+name] = body
    for side in ("L", "R"):
        for end, sign in (("fore", -1), ("aft", 1)):
            k = f"G30_{side}_{end}_carrier"
            out[k+".offset"] = parts[k].translate((sign*.14, 0, 0))
    return out


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    parts = load()
    root = tie.build(parts)
    changes = root | tray.blanks(parts)
    scene = Scene(parts | changes)
    replace = metadata(parts, changes)
    assert len(scene.parts) == 2041 and len(changes) == 19
    for k, q in changes.items():
        hits = scene.hits(q, k)
        assert not hits, (k, hits)
    save(out/"interfaces.csv", replace)
    assert abs(sum(r['delta_g'] for r in replace) - 42.60874) < .001
    print("Net change in g", sum(r["delta_g"] for r in replace), flush=True)
    save(out/"joint.csv", tie.sensitivity())
    save(out/"tray.csv", tray.run(parts, scene.parts))
    save(out/"wheel.csv", wheel.run(parts))
    save(out/"arm.csv", witness.run(parts))
    print("Verified tray, wheel and arm witnesses", flush=True)
    rows, probes = access.run(scene)
    assert len(rows) == len(probes) == 130
    for family, expected in {"arm":(76,49,48,0,55,0), "tray":(34,15,11,5,15,3),
                             "wheel":(16,8,0,8,8,0), "root":(4,0,0,0,0,0)}.items():
        group = [r for r in rows if r["family"] == family]
        assert (len(group), *(sum(bool(r[n]) for r in group) for n in
               ("driver","withdrawal","extended_stem","blockers","after_staging"))) == expected
    save(out/"access.csv", rows)
    path = transfer.run(scene, probes)
    assert sum(r["paired_boxes"] for r in path) == 63964
    save(out/"transfer.csv", path)
    selected = samples(probes, parts)
    save(out/"gauges.csv", [dict(position=i, name=k) for i,k in enumerate(selected,1)])
    write_bundle(out, changes, selected)
    print("Reimported", len(changes), "interface solids and", len(selected), "gauge solids, both formats")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Give a fresh output directory")
    run(Path(sys.argv[1]))
