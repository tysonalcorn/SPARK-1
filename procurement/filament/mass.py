"""Offline S33 cost comparison. Python 3.10+, standard library only.

Supply the public baseline directory. Outputs go beside this script.
Reads mesh geometry and historic estimates only. No machine interfaces.
"""
import argparse
import csv
import hashlib
import io
import math
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PINS = {
    "BOM.csv": "5f50574148171629cc54b30f80777dc9c4de240417d5c4955c954813700c8107",
    "validation/bom-occurrences.csv": "d1b07634959abdaff99948d57204d446e73f592809f088465c9c918353a1fa1e",
    "print/index.csv": "66785695716d1050e89a5ece0ca963e1045f2d80d574aa72b736d83d1e82d1ca",
    "cad/parts.csv": "a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50",
}
# Case: good/attempted feed, usable fraction per roll, coupons per color, g and h each,
# machine-time multiplier, separate occupancy minutes per attempt incl. coupon.
SCENARIOS = {
    "history": ("1", "1", 0, 0, "0", "1", 0),
    "planning": ("0.90", "0.97", 1, 25, "0.75", "1", 10),
    "stress": ("0.75", "0.95", 2, 50, "1.5", "1.15", 20),
}
COST_ID = "SKIN-02"

def read(p, pin=None):
    raw = p.read_bytes()
    if pin and hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError(f"Baseline changed: {p.name}. Reconcile ownership and pricing before replay.")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))

def write(name, rows):
    with (HERE / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def keymap(rows, field):
    mapped = {r[field]: r for r in rows}
    assert len(rows) == len(mapped) and "" not in mapped
    return mapped

def measure(data, ref, cad):
    assert hashlib.sha256(data).hexdigest() == ref["plate_sha256"]
    with ZipFile(io.BytesIO(data)) as obj:
        assert sorted(obj.namelist()) == ["3D/3dmodel.model", "[Content_Types].xml", "_rels/.rels"]
        root = ET.fromstring(obj.read("3D/3dmodel.model"))
    assert root.get("unit") == "millimeter"
    body, = root.findall("{*}resources/{*}object")
    item, = root.findall("{*}build/{*}item")
    assert body.get("id") == item.get("objectid") and item.get("transform") is None
    mesh, = body.findall("{*}mesh")
    v = [tuple(float(p.get(k)) for k in "xyz") for p in mesh.find("{*}vertices")]
    dims = [max(col) - min(col) for col in zip(*v)]
    assert max(abs(float(ref[k]) - d) for k,d in zip(("x_mm","y_mm","z_mm"),dims)) < .001
    edges = Counter()
    moments = []
    for tr in mesh.find("{*}triangles"):
        i,j,k = (int(tr.get(f"v{m}")) for m in (1,2,3))
        assert 0 <= min(i,j,k) and max(i,j,k) < len(v) and len({i,j,k}) == 3
        edges[i,j] += 1
        edges[j,k] += 1
        edges[k,i] += 1
        (a,b,c),(d,e,f),(g,h,l) = v[i],v[j],v[k]
        moments.append(a*(e*l-f*h) + b*(f*g-d*l) + c*(d*h-e*g))
    assert len(moments) == int(ref["triangles"])
    faults = sum(n != 1 or edges[j,i] != 1 for (i,j),n in edges.items())
    volume = math.fsum(moments)/6
    error = abs(volume/float(cad["volume_mm3"])-1)*100
    assert volume > 0 and abs(error - float(ref["volume_error_pct"])) < .000002
    return volume/1000, error, faults

def join(base):
    bom,links,idx,parts = [read(base / name,pin) for name,pin in PINS.items()]
    owners = keymap(bom,"line_id")
    cad = keymap(parts,"id")
    occurrence = keymap(links,"cad_id")
    meshes = keymap(idx,"id")
    assert len(bom)==712 and len(cad)==len(occurrence)==2033 and len(meshes)==62
    assert cad.keys()==occurrence.keys()
    for key, r in occurrence.items():
        assert all(r[k] == cad[key][k] for k in ("module","revision","position"))
        assert r["line_id"] in owners
    assert set(meshes) == {k for k,t in occurrence.items() if t["mesh_member"]}
    assert len(keymap(idx,"member")) == len(keymap(idx,"plate_sha256")) == 62
    archives = sorted({r["archive"] for r in idx})
    assert len(archives)==8
    results = {}
    for name in archives:
        with ZipFile(base/"print"/name) as z:
            selected = [r for r in idx if r["archive"]==name]
            assert sorted(x["member"] for x in selected)==sorted(z.namelist())
            for r in selected:
                key = r["id"]
                o = occurrence[key]
                line = owners[o["line_id"]]
                assert r["qty"]=="1" and r["material"]=="PETG Pro"
                assert r["member"] == o["mesh_member"] == key+".3mf"
                assert r["position"] == o["position"] and r["module"] == o["module"]
                assert line["scope"]=="Vehicle" and line["extended_price"]=="TBD"
                cm3,err,boundary = measure(z.read(r["member"]),r,cad[key])
                results[key] = dict(
                    position=r["position"],cad_id=key,line_id=o["line_id"],module=r["module"],
                    make_buy=line["make_buy"],archive=name,member=r["member"],plate_sha256=r["plate_sha256"],
                    up=r["up"],support=r["support"],review=r["review"],color=r["color"],
                    triangles=r["triangles"],edge_flags=boundary,mesh_cm3=f"{cm3:.7f}",
                    difference_pct=f"{err:.6f}",solid_at_1_27_g=f"{cm3*1.27:.5f}",
                    feed_g=r["historic_feed_g"],seconds=r["historic_seconds"])
    assert not any(q["edge_flags"] for q in results.values()), [q["cad_id"] for q in results.values() if q["edge_flags"]]
    return bom,[results[r["id"]] for r in idx]

def rolls(loads, capacity):
    # First-fit decreasing. Each weight includes a proportional retry buffer.
    free = []
    for amount in sorted(loads,reverse=True):
        assert 0 < amount <= capacity
        index = next((i for i,s in enumerate(free) if s>=amount),len(free))
        if index==len(free):
            free.append(capacity)
        free[index]-=amount
    return len(free)

def simulate(batch, offer, name):
    good, usable, count, sample_g, sample_h, speed, setup = SCENARIOS[name]
    price = D(offer["unit_usd"])
    capacity = D(offer["spool_g"])*D(usable)
    hist = sum(D(r["feed_g"]) for r in batch)
    retry = hist / D(good) - hist
    extra = count * sample_g
    grams = hist + retry + extra
    n = rolls([D(x["feed_g"])/D(good) for x in batch] + [D(sample_g)]*count,capacity)
    minimum = math.ceil(grams/capacity)
    assert n>=minimum
    seconds = sum(D(r["seconds"]) for r in batch)
    runtime = seconds/3600/D(good)*D(speed)
    samples = count*D(sample_h)
    overhead = (len(batch)/D(good)+count)*setup/60
    return dict(
        candidates=len(batch),mesh_cm3=sum(D(r["mesh_cm3"]) for r in batch),
        historical_g=hist,historical_h=seconds/3600,retry_g=retry,
        coupon_count=count,coupon_g=extra,estimated_g=grams,
        candidate_h=runtime,coupon_h=samples,overhead_h=overhead,occupied_h=runtime+samples+overhead,
        minimum_spools=minimum,planned_spools=n,available_balance_g=n*capacity-grams,
        material_draw_usd=grams*price/D(offer["spool_g"]),whole_spools_usd=n*price)

def summary(r):
    out = {}
    for k,v in r.items():
        if isinstance(v,D):
            places = 2 if k.endswith("_usd") else 4
            v = f"{v:.{places}f}"
        out[k] = v
    return out

def main(root):
    if not __debug__:
        raise RuntimeError("Run without optimization to enable checks")
    bom,mesh = join(root)
    grouped = defaultdict(list)
    colors = defaultdict(list)
    for m in mesh:
        grouped[m["line_id"]].append(m)
        colors[m["color"]].append(m)
    assert len(grouped)==58
    price=keymap(read(HERE/"prices.csv"),"color")
    assert colors.keys()==price.keys()
    owners = keymap(bom,"line_id")
    refs = {q["reference_line"]:c for c,q in price.items()}
    assert len(refs)==4 and not (refs.keys() & grouped.keys())
    assert owners[COST_ID]["extended_price"]=="TBD" and owners[COST_ID]["scope"]=="Vehicle"
    for line,shade in refs.items():
        r=owners[line]
        assert r["scope"]=="Feed reference" and r["prior_line"]==COST_ID
        assert D(r["quantity"]) == sum(D(a["feed_g"]) for a in colors[shade])
    detail,totals=[],[]
    for name,settings in SCENARIOS.items():
        per=[]
        for shade,q in price.items():
            vals=simulate(colors[shade],q,name)
            detail.append(summary(dict(case=name,color=shade,reference_line=q["reference_line"],**vals)))
            per.append(vals)
        values={k:sum(v[k] for v in per) for k in per[0]}
        settings=dict(zip(("yield_fraction","usable_fraction","coupon_per_color","g_per_coupon",
                           "h_per_coupon","runtime_multiplier","minutes_per_attempt"),settings))
        values.update({f"solid_g_{tag}":values["mesh_cm3"]*D(rho)
                       for tag,rho in [("low","1.24"),("ref","1.27"),("high","1.30")]})
        assert values["candidates"]==62 and values["historical_g"]==D("5736.6149")
        totals.append(summary(dict(case=name,allocation=COST_ID,**settings,**values)))
    cross=[]
    for r in bom:
        key=r["line_id"]
        members=grouped.get(key,[])
        if members:
            assert len(members)==int(r["quantity"])==int(r["cad_records"])
        role=("allocation only" if key==COST_ID else "color control" if key in refs else
              "installed candidate" if members else "outside mesh set")
        cross.append(dict(line_id=key,scope=r["scope"],role=role,
            mesh_count=len(members),positions=" ".join(x["position"] for x in members),
            mapped_feed_g=sum(D(x["feed_g"]) for x in members) if members else "",
            mapped_seconds=sum(D(x["seconds"]) for x in members) if members else "",
            color_reference=refs.get(key,""),
            planning_allowance_usd=totals[1]["whole_spools_usd"] if key==COST_ID else ""))
    assert sum(c["mesh_count"] for c in cross)==62
    assert sum(bool(c["planning_allowance_usd"]) for c in cross)==1
    write("meshes.csv",mesh)
    write("colors.csv",detail)
    write("scenarios.csv",totals)
    write("crosswalk.csv",cross)
    print("Verified 712 BOM lines, 2033 CAD records, 62 mesh records, 58 part lines and 4 feed references")
    print("Solid volume in cm3:",totals[0]["mesh_cm3"])
    for t in totals:
        print(t["case"],t["estimated_g"],"g,",t["occupied_h"],"h,",t["planned_spools"],"spools, USD",t["whole_spools_usd"])

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline",type=Path,help="Path to the public S33 root containing BOM.csv")
    main(parser.parse_args().baseline)
