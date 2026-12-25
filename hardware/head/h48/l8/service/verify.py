"""Compare exported T8 poses, driver and screw strokes, lock faults and S30 clearance."""
from keeper import (
    D, NATIVE, read, emit, overlap, volume, bounds, local, world, spin, slide,
    box, cx, cz, uv, sector, arc, stops, badge, receiver, fixed, posts, pin,
    gate, core, body, lid, bolt, RISE, TURN,
)
from itertools import combinations, product
import csv
import hashlib

if not __debug__:
    raise ValueError("Verification requires assertions")
report = []


def case(group, item, a, b, block=False):
    v = volume(a.intersect(b)) if overlap(bounds(a), bounds(b)) else 0
    ok = (v > 1e-5) == block
    if not ok:
        print("MISMATCH", group, item, v)
    report.append(dict(group=group, pair=item, expect="block" if block else "clear",
                       mm3=round(v, 8), match=int(ok)))


def along(group, item, shape, table):
    b = bounds(shape)
    for k, q in table.items():
        if overlap(b, bounds(q)):
            case(group, item+"~"+k, shape, q)


# Inputs in micrometres. Limits are proposed measured acceptance windows.
trials = []
for L, C, face, lift, end_loss, top, shift, roof, head, rise in product(
        (7900, 8000), (4950, 5050), (0, 50), (1550, 1650), (0, 600),
        (1200, 1300), (-50, 50), (8350, 8450), (1800, 2000), (3750, 4500)):
    gross = L - C - face - lift
    thread = gross - end_loss
    turn_gap = lift - top - shift
    tip_gap = top + shift + rise - L + C
    guide = L - (roof - head)
    free = roof - head - top - rise - shift
    assert thread >= 400 and turn_gap >= 200 and tip_gap >= 1500
    assert guide >= 1000 and free >= 250
    trials.append(dict(gross=gross, full_form=thread, turn_gap=turn_gap,
                       setback=tip_gap, guided=guide, axial_freedom=free))
assert len(trials) == 1024
extremes = [dict(metric=k, minimum_um=min(t[k] for t in trials),
                 maximum_um=max(t[k] for t in trials), cases=len(trials))
            for k in trials[0]]
# Regress the longer opening lift and an over-chamfered screw pair.
assert min(t["full_form"] - 800 for t in trials) == -250
assert min(t["full_form"] - 200 for t in trials) == 350
emit("tolerances.csv", extremes)
print("stack", [(t["metric"], t["minimum_um"]) for t in extremes])

for tag in ("open", "caught", "park", "out100"):
    table = {k: local(q) for k, q in read(D/"T8.zip", tag).items()}
    assert len(table) == (20 if tag in ("open", "caught") else 22)
    table.update(receiver)
    limits = {k: bounds(q) for k, q in table.items()}
    for k, n in combinations(table, 2):
        if overlap(limits[k], limits[n]):
            case(tag, k+"~"+n, table[k], table[n])
    print(tag, len(report))

G = spin(gate, TURN)
H = slide(G, RISE)
for i, d in enumerate(stops):
    v, w = uv(17.2, d)
    s = str(i)
    m, ins = "C7_M2x8_"+s, "C7_insert_"+s
    case("entry", s, cx(2.05, 172, 175, v, w), gate)
    case("turn", s, arc(17.2, 1.15, 172.4, 173.4, d-15, d), gate)
    case("captured head", s, cx(1.90, 173.55, 175.55, v, w), G)
    case("early turn", s, cx(1.81, 173.05, 175.05, v, w), G, True)
    case("lift shaft", s, cx(1.15, 172.4, 178, v, w), H)
    case("head travel", s, cx(2.05, 172, 180.4, v, w), body)
    case("head max stop", s, cx(1.81, 178.6, 180.6, v, w), body, True)
    case("head min stop", s, cx(1.81, 177.4, 179.4, v, w), H, True)
    case("passage +0.15", s, cx(1.15, 166, 173, v, w), badge["C7_cover"])
    case("passage +0.30", s, cx(1.30, 166, 173, v, w), badge["C7_cover"], True)
    for x, retract in ((1, 0), (1, 5.5), (0, 5.5), (0, 4.90)):
        case(f"joint {x} offset .30 lift {retract}", s,
             badge[m].translate((x+retract, .3, 0)), receiver[ins], retract == 0)

for i, d in enumerate((0, 180)):
    v, w = uv(13.5, d)
    s = str(i)
    case("pickup turn", s, arc(13.5, 1.15, 172.4, 173.4, d-15, d), gate)
    case("pickup core", s, cx(1.15, 171, 178, v, w), core)
    case("pickup throat", s, cx(1.15, 177, 180, v, w), body)
    case("pickup axial", s, cx(2.05, 179.2, 184.8, v, w), body)
    case("pickup stop", s, cx(1.81, 183, 185, v, w), lid, True)

for d in (90, 270):
    envelope = sector(14.1, 19.25, 172.85, 202.0, d-27.5, d+19.5)
    along("tab sweep", str(d), envelope, fixed | posts)

for d in stops+[0, 180]:
    v, w = uv(17.2 if d in stops else 13.5, d)
    start = 174 if d in stops else 181.2
    along("driver 2.10 plus 0.15", str(d), cx(1.20, start, 289, v, w),
          fixed | pin | {"gate": H})
    case("driver 2.80", str(d), cx(1.4, 184, 191, v, w), lid, True)

for mode, shape in [("bolt", cz(1.50, -96, 30.5)), ("head", cz(2.75, -96, -24.5)),
                    ("socket", cz(5.0, 24.5, 96))]:
    along("lock access", mode, shape, {"gate": H} | fixed)

for angle in (-1, 0, 7.5, 11, 15, 16):
    for r in (-.15, 0, 2.0, 3.5, 4.25, 4.5):
        if angle > 11 and r > 3.5:
            continue
        # Smaller 2.30 pin core, fixed center. Threading and wear remain outside the model.
        case("false lock", str((angle, r)), cz(1.15, -24.5, 24.5),
             slide(spin(gate, angle), r), True)
for dx in (-.5, -.3, 0, .3, .5):
    case("nominal centered bolt", str(dx), bolt, slide(H, dx), abs(dx) > .2)

for a in (14, 15, 15.35):
    h = slide(spin(gate, a), 3.75)
    for i, d in enumerate(stops):
        v, w = uv(17.2, d)
        tag = str(i)+"/"+str(a)
        case("loaded shaft +0.15", tag, cx(1.15, 175, 177, v, w), h)
        case("loaded 3.62 head", tag, cx(1.81, 176.9, 178.8, v, w), h, True)
        case("undersize 2.2 head", tag, cx(1.1, 176.9, 178.8, v, w), h)

parts = D.parents[4] / "cad" / "parts.csv"
assert hashlib.sha256(parts.read_bytes()).hexdigest() == "a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50"
with parts.open() as f:
    body_rows = [r for r in csv.DictReader(f) if r["revision"] != "L3"]
assert len(body_rows) == 1257
all_head = read(NATIVE, "installed")
stationary = {k: q for k, q in all_head.items() if k not in badge}
assert len(all_head) == 801 and len(stationary) == 791
bd = {k: bounds(q) for k, q in stationary.items()}
for tag, env in [("nose", cx(20.05, 167, 275)), ("body", cx(31.0, 178, 303)),
                 ("bit", cx(23, 180, 299)), ("cross", box(190.8, 201.4, -5.3, 5.3, -96, 96))]:
    t = world(env)
    b = bounds(t)
    hits = [m["id"] for m in body_rows if overlap(b, tuple(map(float, m["bounds_mm"].split())))]
    print(tag, "S30 body candidates", hits)
    assert not hits
    for k, q in stationary.items():
        if overlap(b, bd[k]):
            case("envelope "+tag, k, t, q)
emit("clearance.csv", report)
print("comparisons", len(report), "expected blocks", sum(t["expect"] == "block" for t in report),
      "mismatches", sum(1-t["match"] for t in report))
assert all(t["match"] for t in report)
