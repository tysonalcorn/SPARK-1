"""Independent L34 checks. Pass a folder containing the six frozen CSVs. No motion approval."""
import csv
import hashlib
import math
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
PINS = {
    "spin34": "aa0d038dec9e380ff6f0a8be83e22420380902fc7dd3e4c0a363676fa57c40bc",
    "arrest34": "a62802deac3fefc36796d63560b409f7fca725390aad26ff70d40eb4358cda49",
    "traction34": "3afdcac567fb80595a0e0a3ef77799e7ca739e84f70225aaf4f3b7e9ec1b7520",
    "web_tolerance": "93dbd25c107e9ddd751b8f3311fd881cc1bb3b8abb995a92193af3dc90cce025",
    "web_tools": "d92996c937aee17f744e8775cb664812e2403490607c3385a59b38c8f301b0bf",
    "mass34": "61ae3c3cd59610df78ab5f9a7dd550f991a0244c42b611836f45f0069878e12f",
}

def read(name):
    matches = [p for p in ROOT.rglob(name + ".csv")
               if hashlib.sha256(p.read_bytes()).hexdigest() == PINS[name]]
    if not matches:
        raise ValueError("Missing frozen " + name)
    with matches[0].open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))

mass = {(r["variant"],r["category"]):float(r["kg"]) for r in read("mass34")}
fixed, moving = mass["F34","named"], mass["R34B","with ring"]
assert math.isclose(moving - mass["R34B","named"], .280)
print(f"Fixed {fixed:.6f} kg, rotary {moving:.6f} kg, difference {moving-fixed:.6f} kg before omitted hardware")

# Constant adverse output torque A from fault onset. Drive wheel decoupled.
# Work at target travel theta: brake * (theta - unbraked travel) = initial KE + A*theta.
theta = math.radians(10)
w = math.pi/60  # 0.5 rpm
t = .030
acc = 4.5 * math.sqrt(2) * 9.81
trial = 9.
def free(A, J, delay=t):
    return w*delay + .5*A*delay**2/J

def brake(A, J, delay=t):
    if free(A, J, delay) >= theta:
        return math.inf
    return (.5*J*w*w + A*theta)/(theta - free(A, J, delay))

def max_moment(J, B=trial, drive=2.2):
    # kg mm, all moving mass including any offset item
    max_A = (B*(theta-w*t) - .5*J*w*w)/(theta+.5*B*t*t/J)
    return 1000*(max_A-drive)/acc

spin = [r for r in read("spin34") if r["variant"] == "R34B"]
assert len(spin) == 3
print("Rotating RU share, first moment kg mm, detached/slip Nm at 30 ms, no-brake angle at 40 ms, limiting slip delay, max first moment for 9 Nm, max body offset with extra")
for r in spin:
    m = float(r["kg"])
    j = float(r["coast_J"])
    p = m * math.hypot(float(r["x"]), float(r["y"]))
    J = j + .25*.17**2
    A = (27.5*m + .25*170)*acc/1000
    slip = A + 2.2
    delay = 2*theta/(w + math.sqrt(w*w + 2*slip*theta/J))
    cap = max_moment(J)
    print(f"{r['RU_outer_fraction']} {p:.3f} {brake(A,J):.3f}/{brake(slip,J):.3f} "
          f"{math.degrees(free(slip,J,.040)):.3f} deg {1000*delay:.3f} ms {cap:.3f} kg mm {(cap-42.5)/m:.3f} mm")
    assert brake(slip,J) > trial and slip > trial
    print(f"  9 Nm at 30 ms, no extra: offset limit {max_moment(j)/m:.3f} mm, "
          f"adverse alignment of existing mass and extra: {brake((p+42.5)*acc/1000+2.2,J):.3f} Nm")
    if float(r["RU_outer_fraction"]) == .5:
        assert round(brake(A,J),2)==16.09 and round(brake(slip,J),2)==25.68
        print(f"  Tangential reaction for a hypothetical independent brake at 89.5 mm: {brake(slip,J)/.0895:.1f} N")

# Contact cannot simultaneously enforce drive minimum and maximum for all friction cases.
grip = read("traction34")
for r in grip:
    assert math.isclose(float(r["traction_Nm"]),float(r["mu"])*float(r["preload"])*.0895)
print(f"Normal preload window {1.65/(.25*.0895):.3f} N minimum > {2.2/(.80*.0895):.3f} N maximum")

# Separate idealized axial energy screen with constant deceleration load and linear pad.
catch = read("arrest34")
for r in catch:
    gap, stroke = float(r["gap"]), float(r["stroke"])
    assert math.isclose(2*float(r["mass"])*5.5*9.81*(gap+stroke)/stroke,float(r["single_peak"]))
    assert abs(1.5-gap-stroke-float(r["margin_to_face"])) < 1e-12
m_max = max(float(r["kg"]) for r in spin)+.25
print(f"Axial rows {len(catch)}, nonpositive face clearance {sum(float(r['margin_to_face'])<=0 for r in catch)}")
for gap,stroke in [(.70,.50),(1.30,.10)]:
    F = 2*m_max*5.5*9.81*(gap+stroke)/stroke
    print(f"  Moving challenge {m_max:.4f} kg, gap/stroke {gap:.2f}/{stroke:.2f} mm: {F:.1f} N one pad, {1.5-gap-stroke:.2f} mm residual")

# Compare scalar budget with actual vector sum for concentric uniform expansion and rotation.
web = [r for r in read("web_tolerance") if r["mode"]=="web"]
for r in web:
    scalar = .15 - 2*float(r["radial_per_part"]) - 30*24e-6*float(r["differential_K"])
    assert abs(scalar-float(r["clearance"]))<1e-10
R = 30.
d = R*24e-6*40
a = math.radians(.05)
left = .15 - 2*.05
rem = left-math.hypot(d,2*math.sqrt(R*(R+d))*math.sin(a/2))
angle = math.degrees(2*math.asin(math.sqrt((left**2-d**2)/(4*R*(R+d)))))
print(f"F34 clock 0.05 deg scalar margin {left-d-2*R*math.sin(a/2):.6f} mm, "
      f"concentric {rem:.6f} mm, concentric limit {angle:.6f} deg")
tools = read("web_tools")
closed = [r for r in tools if r["stage"]=="closed"]
assert len(closed)==6 and all(int(r["blocks"]) and "roof" in r["against"] for r in closed)
print("Closed M6 bit approaches blocked 6/6. All results are digital screens only.")

