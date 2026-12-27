# SPDX-License-Identifier: MIT
"""Offline EE75 consent-table audit. Run python3 -B logic75.py PATH_TO_ee75/tables"""
import csv
from itertools import combinations, product
from pathlib import Path
import sys


def read(name):
    with (Path(sys.argv[1]) / name).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert all(r["release"] == "0" for r in rows)
    return rows


def bits(r, fields):
    values = tuple(int(r[k]) for k in fields.split())
    assert set(values) <= {0, 1}
    return values


# Distinct circuit designations are necessary but cannot prove isolation.
branches = read("branches.csv")
codes = "CDMVHX"
assert len(branches) == 6 and {r["grant"] for r in branches} == set(codes)
labels, blanks = [], []
for r in branches:
    g = r["grant"]
    assert r["energized"] == "0"
    for field in ("local_pair", "witness"):
        pair = r[field].split(" / ")
        assert len(pair) == 2 and all(s.startswith(g) for s in pair)
        labels.extend(pair)
    blanks.extend(r["physical_blank"].split(" and "))
assert len(set(labels)) == 24 and len(set(blanks)) == len(blanks) == 7

inputs = "pressed prior_low proof_ok safe_pause authorization live_connection"
profiles = {g: {} for g in codes}
for row in read("state_cases.csv"):
    p, key = profiles[row["request"]], bits(row, inputs)
    assert key not in p
    p[key] = bits(row, "eligible_edge actual_permit")
    assert p[key] == (int(all(key)), 0)
grid = set(product((0, 1), repeat=6))
assert all(p.keys() == grid for p in profiles.values())
veto = sum(p[k] == (0, 0) for p in profiles.values() for k in grid if sum(k) == 5)
assert veto == 36
print("Six requests, 24 distinct request/witness labels, seven blank labels.")
print("384 static rows. Six eligible edges, 36/36 single-low vetoes, zero actual permits.")

# A fault that substitutes the entire result profile of another channel
# is invisible when each is tested separately with identical input vectors.
same = sum(profiles[a] == profiles[b] for a, b in combinations(codes, 2))
assert same == 15
print(f"{same}/15 pairwise profile swaps leave all per-request results unchanged.")
print("No joint requests, proof misrouting, common-supply fault or timed reset tested.")

ports = {}
for row in read("exposure.csv"):
    key = bits(row, "h0 V1 H1 X1")
    assert key not in ports and row["qualified"] == "0"
    actual = bits(row, "dock_ID DDC_risk USB_device_risk link_risk")
    h, v, u, x = key
    assert actual == (h, h*v, h*u, h*x)
    ports[key] = actual
assert ports.keys() == set(product((0, 1), repeat=4))
assert ports[1, 0, 0, 0] == (1, 0, 0, 0)
print("16 separate connector cases. H0 alone flags dock ID even with V1/H1/X1 absent.")
print("Each downstream risk appears in 4/16 cases. No measured exposure or isolation proof.")
