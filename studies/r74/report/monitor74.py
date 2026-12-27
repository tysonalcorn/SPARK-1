# SPDX-License-Identifier: MIT
"""S69 local monitor contacts in mm. Registration is conditional on clip geometry."""
import csv, sys
from math import sqrt, acos
from pathlib import Path

s = Path(sys.argv[1])
def table(n):
    with (s / (n + ".csv")).open(newline="") as fh:
        return list(csv.DictReader(fh))

# Local case coordinates in the frozen dimensional model. PD12 covers x -53 to
# -33, y 19 to 63, z 554 to 609. The curved lead has a straight segment
# along Y centered at x=0, z=737. The dimensions below are envelope data only.
index = {r["id"]:float(r["dz"]) for r in table("out/panel_index")}
centers = [679.5 + index["E73_panel_MM20_"+str(i)] for i in range(4)]
assert centers == [679.5]*2 + [671.5]*2

def compare(k, target, shift):
    y = (28,52)[k-2]
    z = 679.5+shift
    if target == "fixedLead":
        gap = 737 - 4 - (z + 58.3)
        h = max(0, min(8, -gap))
        area = 16*acos((4-h)/4) - (4-h)*sqrt(8*h-h*h)
        return max(0,gap), area*17.5
    if target == "E73_panel_PD12":
        gap = z - 58.3 - 609
        return max(0,gap), max(0,-gap)*9*(min(63,y+17.5)-y)
    if target == "E25_hat_P":
        # x=72.5 common tangent and z=662..697 shared height
        assert z-58.3 < 662 and z+58.3 > 697
        return 0,0
    return None

n = 0
for row in table("out/offset")+table("out/monitor_shift"):
    dw = float(row["dz"]) + (index[row["id"]] if "target" in row else 0)
    t = row.get("other") or row["target"]
    check = compare(int(row["id"][-1]), t, dw)
    if check:
        gap, vol = check
        assert abs(gap-float(row["gap_mm"])) < 1e-6, row
        assert abs(vol-float(row.get("common_mm3") or row["mm3"])) < 1e-6, row
        n += 1
print(f"{n} gap and overlap pairs checked. Before shift, {compare(2,'fixedLead',0)[1]:.4f} mm3 per case.")
print("At -8 mm, lead and PD12 clear by 3.2 and 4.2 mm. Clear interval -12.2 to -4.8 mm, endpoints touch.")
print(f"+3.5 mm error gives {compare(2,'fixedLead',-4.5)[1]:.4f} mm3 per case at lead.")
print("-4.5 mm error at PD12 gives",*(round(compare(i,'E73_panel_PD12',-12.5)[1],2) for i in [2,3]),"mm3.")

# Even granting one arbitrary common clip offset, the least achievable
# maximum mismatch is half the range of the four housing center elevations.
residual = (max(centers)-min(centers))/2
print(f"Same fixed clip on one straight horizontal rail: at least {residual:.1f} mm registration error.")
print("Face contact cannot show all four latched. Check actual back datum, orientation and separate offsets.")
original = {r["tag"]:r for r in table("in/wires")}
unknown = []
for r in table("out/lead_review"):
    q = original[r["id"]]
    assert all(r[key]==q[key] for key in ("source","sink"))
    assert r["cut_approved"] == q["cut_length_released"] == "0"
    if not q["L1centres"]:
        assert r["bound_L1"] == "TBD"
        unknown.append(r["id"])
    else:
        dz = abs(index["E73_panel_"+r["sink"]])
        assert abs(float(r["bound_L1"])-float(q["L1centres"])-dz)<1e-6
        assert q["stock_screen_mm"] == r["ref_stock"]
assert unknown == ["LB6","RB6"] and len(table("out/lead_review")) == 6
print("Four Manhattan bounds increase by 8 mm. LB6 and RB6 unknown. No approved cable lengths.")
