# SPDX-License-Identifier: MIT
"""EE75 partial prices and dry labels. Run with tables/ [S70-G75/updated.csv]."""
import csv
from collections import Counter
from decimal import Decimal as D
from math import ceil
from pathlib import Path
import sys


def keyed(name, key):
    with (Path(sys.argv[1]) / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    index = {r[key]: r for r in rows}
    assert len(index) == len(rows) and all(r["release"] == "0" for r in rows)
    return index


bom = keyed("bom", "code")
links = keyed("relation", "code")
costs = keyed("costs", "stage")
assert len(bom) == 109 and links.keys() == bom.keys()
assert len(costs) == 12 and costs.keys() == {b["stage"] for b in bom.values()}
for code, b in bom.items():
    assert links[code]["stage"] == b["stage"]
    assert links[code]["decision"] == "no vehicle total increment"
    if b["packs"]:
        assert int(b["packs"]) == ceil(D(b["installed"])/D(b["per_pack"]))
    if b["kind"] == "buy":
        assert D(b["packs"]) * D(b["pack_price"]) == D(b["partial"])
    else:
        assert b["kind"] == "open" and not any(b[k] for k in ("currency", "pack_price", "partial"))
assert Counter(b["currency"] for b in bom.values()) == {"USD": 73, "EUR": 2, "": 34}
for stage, summary in costs.items():
    rows = [b for b in bom.values() if b["stage"] == stage]
    assert len(rows) == int(summary["lines"])
    assert sum(b["kind"] == "open" for b in rows) == int(summary["open"])
    for cc in ("USD", "EUR"):
        assert sum(D(b["partial"]) for b in rows if b["currency"] == cc) == D(summary[cc])
print("109 rows across 12 stages. 73 USD, 2 EUR, 34 open. No vehicle additions.")
print("Desk USD %s with %s open. Retired, alternative and reserve lots stay separate." %
      (costs["desk"]["USD"], costs["desk"]["open"]))

loom, labels = keyed("loom", "tag"), keyed("tags", "marker")
assert len(loom) == 73 and len(labels) == 146
for tag, wire in loom.items():
    assert wire["cut_release"] == "0"
    for side, end in (("A", "from_point"), ("B", "to_point")):
        label = labels[tag + "-" + side]
        assert label["terminal"] == wire[end] and label["state"] == "OPEN dry"
        assert label["stock_mm"] == wire["stock_mm"]
known = [D(w["stock_mm"]) for w in loom.values() if w["stock_mm"] != "TBD"]
print(f"73 wiring groups, 146 matched dry labels. {len(known)} stock lengths, {73-len(known)} TBD, zero released cuts.")

if len(sys.argv) == 3:
    with Path(sys.argv[2]).open(encoding="utf-8", newline="") as f:
        lots = {r["lot"]: r for r in csv.DictReader(f)}
    # First-token matches include alternatives. Never treat them all as coverage.
    ids = [r["S70"].split()[0] for r in links.values() if r["S70"].split()[0] in lots]
    assert (len(ids), len(set(ids))) == (70, 66)
    for lot, codes in (("Pololu3415", ("U6", "U7")), ("Pico4864", ("L44/L44-064", "L44/L44-087"))):
        assert all(links[c]["S70"] == lot for c in codes)
        assert sum(int(bom[c]["installed"]) for c in codes) == int(lots[lot]["required"])
        assert sum(D(bom[c]["partial"]) for c in codes) == D(lots[lot]["low"]) == D(lots[lot]["high"])
    assert D(bom["J02"]["partial"]) - D(lots["EE74/J02"]["low"]) == D("-0.40")
    assert lots["73-U11"]["low"] == lots["73-U12"]["low"] == "TBD"
    print("70 cross-references to 66 S70 lots. Eight Pololu sensors and two Picos already counted.")
    print("J02 repricing -0.40 USD only. U11/U12 comparisons do not close the open S70 lots.")
