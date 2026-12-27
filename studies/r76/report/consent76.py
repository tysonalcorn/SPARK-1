# SPDX-License-Identifier: MIT
"""EE76 records and resistive bounds only. Run with the tables directory."""
import csv
import sys
from collections import Counter
from decimal import Decimal as D
from itertools import product
from pathlib import Path

def read(name):
    with (Path(sys.argv[1]) / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows and all(x["release"] == "0" for x in rows), name
    return rows

def keyed(name, key):
    rows = read(name)
    index = {r[key]: r for r in rows}
    assert len(index) == len(rows)
    return index

# Match ordered units, including pack quantities, before grouping by currency.
cost = keyed("cost", "code")
coverage = keyed("coverage", "id")
assert cost.keys() == coverage.keys() and len(cost) == 115
opened, counts, totals = Counter(), Counter(), Counter()
for code, x in cost.items():
    source = coverage[code]
    assert source["quantity"] == x["installed"] and source["add_to_station"] == "0"
    if x["purchase"] == "open":
        assert not x["extension"]
        opened[x["section"]] += 1
        continue
    key = x["section"], x["currency"], x["purchase"]
    amount = D(x["order_units"]) * D(x["unit_reference"])
    assert amount == D(x["extension"])
    counts[key] += 1
    totals[key] += amount
summaries = read("subtotals")
assert len(summaries) == len(counts)
for r in summaries:
    k = r["section"], r["currency"], r["category"]
    assert counts.pop(k) == int(r["lines"]) and totals[k] == D(r["partial"])
    assert opened[k[0]] == int(r["section_open"])
partial = Counter()
for (section, currency, category), value in totals.items():
    if category == "hardware":
        partial[currency] += value
matched = [x for c, x in cost.items() if x["purchase"] == "hardware" and coverage[c]["price_match"] == "1"]
assert len(matched) == 45 and sum(opened.values()) == 33
print(f'115 comparisons, 73 hardware refs incl desk/fixture USD {partial["USD"]} and EUR {partial["EUR"]}, 9 excluded, 33 open overall')
print("45 hardware refs marked price matches, 0 station additions. Never add these partials to station totals.")

pins = keyed("pinmap", "tag")
tags = keyed("tags", "marker")
assert len(tags) == 2 * len(pins) == 146
for tag, r in pins.items():
    assert r["cut_release"] == "0"
    for side, field in [("A", "from_point"), ("B", "to_point")]:
        t = tags[tag + "-" + side]
        assert (t["terminal"], t["stock_mm"], t["state"]) == (r[field], r["stock_mm"], "OPEN dry")
ends = {"Ra": ("REQ+", "PB COM"), "Rb": ("REQ_SENSE", "PB NO"),
        "Lp": ("PROVED +5", "LED anode"), "Ln": ("SENSE −", "LED cathode")}
for ch, suffix in product("CDMVHX", ends):
    x = pins[ch + suffix]
    a, b = ends[suffix]
    assert (x["from_point"], x["to_point"]) == (f"monitored {ch} {a}", f"{ch} {b}")
    assert "No request accepted" in x["EE76"]
print("73 tagged paths, 146 open dry endpoints,", sum(x["stock_mm"] == "TBD" for x in pins.values()), "stock lengths TBD incl sealed vacancy")
states = read("isolation")
inputs = "cover_on H0_lead VGA HID data".split()
assert len(states) == 32
assert {tuple(int(r[k]) for k in inputs) for r in states} == set(product((0, 1), repeat=5))
for r in states:
    connected = any(int(r[k]) for k in inputs[1:])
    assert int(r["any_connection"]) == connected
    assert int(r["allowed_as_drawn"]) == (int(r["cover_on"]) and not connected)
    assert all(r[k] == "0" for k in "motion camera microphone video keystrokes export charge".split())
print("6 request/lamp groups, 24 loose leads. 32 cover/lead states, 1 permitted (covered, disconnected). No enable or fault proof.")

lengths = read("lengths")
expected = {"J51." + str(i) for i in (1, 2, 4, 5, 6, 7, 8)} | {"P05"}
assert len(lengths) == 16 and {(x["id"], x["side"]) for x in lengths} == set(product(expected, ("head", "body")))
assert "Vacant" in pins["J51.3"]["EE76"]
assert all(cost[k]["installed"] == "7" for k in ("J52-H", "J52-B"))
stock, shortest = Counter(), D(0)
for x in lengths:
    needed = sum(D(x[k]) for k in ("model_mm", "tail_allowance", "terminal_allowance"))
    proposed = D(x["proposed_mm"])
    assert proposed - needed == D(x["residual_mm"]) >= 0
    if x["id"] == "P05":
        shortest += needed
        stock["P05"] += proposed
    elif x["id"] != "J51.8":  # cavities 4 and 8 use one twisted pair
        stock[x["material"]] += proposed
for mat, code in [("6714", "W76a"), ("CAN24TST120", "W76b")]:
    assert D(cost[code]["installed"].split()[0]) * 1000 == stock[mat]
print(f'J51 cavity map vs J52 hardware: 7 contacts per side, {stock["6714"]} mm singles, {stock["CAN24TST120"]} mm pair. No cut release.')

# P05 loop coefficient and fixed series term from 20 C rows. 24 V uses tabulated wire R.
results = Counter()
for x in read("voltage"):
    m, i, v, temp, extra, rw = (float(x[k]) for k in ("m", "A", "V", "C", "extra_ohm", "Rwire"))
    usb = x["link"] == "P05"
    if usb:
        assert abs(rw - .478*m*(1 + .00393*(temp-20))) < 1e-8
    other = (.435 if usb else .04) + extra
    load = v - i*(rw + other)
    assert abs(other - float(x["Rother"])) < 1e-8
    assert abs(load - float(x["at_load"])) < 1e-7
    assert abs(i*(v-load) - float(x["I2R_W"])) < 1e-7
    if usb:
        assert float(x["limit"]) == 4.75 and abs(load-4.75-float(x["margin"])) < 1e-7
        results[m, load >= 4.75] += 1
    else:
        assert x["limit"] == "open"
assert results == {(2, True): 4, (2, False): 20, (1.2, True): 11, (1.2, False): 13}
hot = .478*(1 + .00393*40)
max_mm = 1000*((5.1-4.75)/.3-.535)/hot
assert max_mm < float(shortest) < stock["P05"] == 1200
print("P05 voltage only: 4/24 pass at 2 m, 11/24 at 1.2 m. Both 24 V rail limits open.")
print(f"5.10 V, 300 mA, 60 C, +0.10 ohm: max {max_mm:.2f} mm vs route plus allowances {shortest:.2f} mm, deficit {float(shortest)-max_mm:.2f} mm.")
