# SPDX-License-Identifier: MIT
"""Check S71 sampled return coordinates and EE76 fit records. Args: S71 study, EE76 tables."""
from pathlib import Path
from itertools import product
from math import dist, isclose
import csv
import sys

s, e = map(Path, sys.argv[1:])

def read(file, key=None):
    with file.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows and all(r["release"] == "0" for r in rows)
    if key is None:
        return rows
    ids = {r[key]: r for r in rows}
    assert len(ids) == len(rows)
    return ids

# Negative control tests whether an unobstructed jaw stroke requires a moving plug.
a = read(s / "out/access.csv", "case")
for key, n, hits in [("unloaded_negative",68,0), ("tool_back",108,6),
                     ("jaw_02",152,0), ("jaw_05",152,68), ("fingers",2,2)]:
    assert (int(a[key]["samples"]), int(a[key]["hits"])) == (n,hits)
print("S71 empty jaw 68 samples clear. Straight return 6 hits in 108 samples. Finger volumes 2 hits.")
print("Jaw offset screens 0.2 / 0.5 mm: 0 / 68 hits in 152 samples each. No verified housing grip.")

# Reconstruct each tool path independently. Offset is a scenario label, not part of x.
r = read(s / "out/return_path.csv")
assert len(r) == 1068 and all(int(x["hits"]) == float(x["sum_mm3"]) == 0 for x in r)
exit_y = [*range(21,26), *range(28,101,3), 104, 107]
schedule = [("back",i/2,16) for i in range(41)]
schedule += [("lift",20,d) for d in range(15,-1,-1)]
schedule += [("exit",y,0) for y in exit_y]
lengths = {}
for line, jaw, offset in product("JU", ("jaw1","jaw-1"), (-.2,0,.2)):
    path = [x for x in r if (x["line"],x["tool"],float(x["offset"])) == (line,jaw,offset)]
    assert len(path) == len(schedule) == 89
    dx = {("J","jaw1"):-9.5, ("U","jaw-1"):6.35}.get((line,jaw),0)
    points = []
    for x,(segment,y,d) in zip(path,schedule):
        assert (x["segment"],float(x["y"]),float(x["down"])) == (segment,y,d)
        shift = dx*min(1,max(0,(y-13.5)/6.5))
        assert isclose(shift,float(x["x"]),abs_tol=1e-8)
        points.append((shift,y,d))
    steps = [dist(p,q) for p,q in zip(points,points[1:])]
    assert max(steps) == 4
    if dx:
        lengths[line] = sum(steps)
assert sum(int(x["pairs"]) for x in r) == 2517
print("S71 12 x 89 samples, 2517 candidate pairs, zero recorded hits. Largest sampling gap 4 mm.")
print(f'At 16 mm drop, lateral shifts after Y13.5 to Y20, lift then exit Y107. J/U deflected paths {lengths["J"]:.3f}/{lengths["U"]:.3f} mm.')

# Keep separate the L52/D71 grip fit, EE76 guide, mate and axial tool tests.
current = read(s / "ee/current.csv", "test")
for trial, expected in [("0.5_0.5_0.35",0),("0.63_0.63_0",2),("0_0_0.46",4),("0_0_-0.46",4)]:
    assert int(current["revision_grip_"+trial]["conflicting_pairs"]) == expected
print("S71 grip X/Y/Z +0.50/+0.50/+0.35 clear. At Z +/-0.46 alone four interfering pairs each.")
check = read(e / "check.csv", "test")
insertion = read(e / "insertion.csv", "test")
closed = check["closed negative"]
assert int(closed["hits"]) == 3 and float(closed["mm3"]) == 243
for link,stroke,other in product("JU", range(17), (0,16)):
    assert int(insertion[f"axial {link} ({stroke}, {other})"]["hits"]) == 0
for sign in (-1,1):
    for link in "JU":
        assert int(check[f"guide {link}{sign*.2}"]["hits"]) == 0
    for stroke in (0,3.5,7,16):
        for link,offset,hit in [("J",.1,False),("J",.2,stroke<7),("U",.2,False),("U",.5,stroke<16)]:
            mate = check[f"mate {link} ({sign*offset}, {stroke})"]
            assert int(mate["hits"]) == hit
print("EE76 axial samples clear 68/68, closed hatch negative 3 hits (243 mm3).")
print("EE76 J guide clears +/-0.2 mm yet mate binds at strokes 0 and 3.5 mm, clears by 7. U mate binds at +/-0.5 through stroke 7.")
print("HOLD. Separate sampled envelopes cannot verify continuous extraction, housing load transfer, latch or cable slack.")
