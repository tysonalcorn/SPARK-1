# SPDX-License-Identifier: MIT
"""R70 independent L47 screens. Python 3, table directory as sole argument."""
import csv
import math
import sys
from pathlib import Path


def verify(ok, reason):
    if not ok:
        raise ValueError(reason)


def records(name, count):
    with (Path(sys.argv[1]) / name).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    verify(len(rows) == count and all(q["release"] == "0" for q in rows), name)
    return rows


def check(x, y, tol=1e-7):
    verify(abs(x - float(y)) <= tol, (x, y))


# Mass of only the two L47 STEP groups. The drive group contains a replacement deck.
support = records("parts47.csv", 74)
drive = records("drive47.csv", 24)
parts = {q["id"]: q for q in support + drive}
verify(len(parts) == 98, "Duplicate part")
brake_z = list(map(float, parts["A47_SL07"]["bounds"].split()))[2::3]
check(brake_z[0], 847)
check(brake_z[1], 865)
mass = sum(float(q["kg"]) for q in parts.values())
rot = sum(float(q["kg"]) for q in support if q["rotating"] == "1")
check(mass, 5.8037750762)
check(rot, 1.6953944654)
print(f"98 listed components {mass:.6f} kg, support marked rotating {rot:.6f} kg")


# Opposed circular segments in a plane normal to the shaft. In these small
# translations neither the hollow shaft ID nor the remote fixing holes intersect.
def interference(shaft, bore, offset, depth):
    if offset <= bore - shaft:
        return 0.
    x = (shaft**2 + offset**2 - bore**2) / (2 * offset)
    def segment(radius, h):
        return radius**2 * math.acos(h / radius) - h * math.sqrt(radius**2 - h**2)
    return depth * (segment(shaft, -x) - segment(bore, offset - x))


# Local section radii from stock47 and power47, all dimensions in mm.
cases = records("catch47.csv", 126)
stem = [q for q in cases if q["part"] == "stem" and float(q["z"]) == 0]
verify(len(stem) == 6, "stem radial samples")
for q in stem:
    d = float(q["r"])
    check(1.25 - d, q["combined_radial"])
    check(interference(21.25, 22.5, d, 16), q["mm3"], 2e-5)
for d, witness in ((.021, .092878), (.5, 211.196738), (1.25, 548.639397)):
    volume = interference(12.5, 12.52, d, brake_z[1] - brake_z[0])
    check(volume, witness, 2e-5)
    print(f"Offset {d:.3f} mm, brake overlap {volume:.4f} mm3, bridge gap {1.25-d:.3f} mm")

# The centerline bore witness assumes the brake housing stays fixed.
lever = float(parts["L47_RU85_inner"]["z"]) - brake_z[0]
tilt = math.degrees(math.atan(.02 / lever))  # ignoring projected radius growth
print(f"First radial touch no later than {tilt:.5f} deg for tilt about the bearing center")

# Removed deck, originally 435.877 g. No credit for absent attachments.
heads = records("mass47.csv", 8)
for host in ("S63P", "G67"):
    h = [q for q in heads if q["host"] == host]
    parked = next(float(q["head"]) for q in h if q["study"] == "P")
    for q in h:
        if q["study"] == "Y":
            check(parked + sum(float(a["kg"]) for a in drive) - .43587713644 +
                  float(q["extra"]), q["head"])
print(f"Parked {parked:.4f} kg, yaw before allowances {parked + sum(float(a['kg']) for a in drive) - .43587713644:.4f} kg")

# EE70 dispatch per supply, 5% higher demand. No transfer of surplus.
demand = records("demand47.csv", 45)
for q in demand:
    dispatch = {"cold": 509.933008, "mild": 666.835472, "warm": 784.51232}[q["environment"]]
    for side in ("D", "U"):
        check(dispatch - 1.05 * float(q[side]), q[side + "5"])
    verify(q["trip"] == "mixed3" and q["environment"] == "warm" or
          float(q["D5"]) < 0, q)
warm = {float(q["extra"]): q for q in demand if q["trip"] == "mixed3"
        and q["environment"] == "warm" and float(q["duty"]) == .1}
a, b = warm[0], warm[1.74]
margin = float(b["D5"])
check(float(b["U5"]), 95.0752773622)
slope = (float(a["D5"]) - margin) / 1.74
check(float(a["D5"]) - slope * .69, warm[.69]["D5"])
print(f"Warm 3h high allowance propulsion {margin:.5f} Wh, equivalent to {1000*margin/slope:.1f} g more")
print(f"Unfactored average load increment to break even {margin/(3*1.05):.4f} W")

# Free fall from rest until axial catch engagement. The linear force profile
# has twice the travel-averaged reaction. The stroke is a sensitivity only.
gap = next(float(q["combined_axial"]) for q in stem if float(q["r"]) == 0)
for stroke in (.05, .2):
    mean_per_kg = 9.80665 * (gap + stroke) / stroke
    print(f"Axial stroke {stroke:.2f} mm, mean {mean_per_kg:.2f} N/kg, linear peak {2*mean_per_kg:.2f} N/kg")

# Independent pre-engagement impulse and post-engagement work check at 1 rpm.
for q in records("cutoff47.csv", 432):
    if (q["drive"], float(q["J"]), float(q["rpm"])) != ("jam", .028, 1):
        continue
    D = .53936575 * 4
    check(D, q["feed"])
    t = .064 + 60 / 16384
    impulse = .06 * 4.085235735 * .012504 * ({"off3":1,"heavy":1.55,"upper":1.85}[q["mode"]])
    def stop(ms):
        u = ms / 1000
        p = .028 * math.pi / 30 + .21*t + D*u + impulse
        area = math.pi*t/30 + (.105*t*t + D*u*(t-u/2) + impulse*(t-.0015))/.028
        return 1 + math.degrees(area + p*p/(2*.028*(.882-.21)))
    check(stop(float(q["ideal_ms_cap1000"])), 10)
    print(f"{q['mode']} jam at 10/20 ms {stop(10):.3f}/{stop(20):.3f} deg, cutoff {float(q['ideal_ms_cap1000']):.3f} ms")

# Opposite patch normal reactions at 24.05 mm, combined challenge scaled 4.8.
q = next(q for q in records("fallback47.csv",189) if q["event"] == "combined"
         and float(q["k"]) == 4.8 and float(q["contact_share"]) == 1)
load = 4.8 * 220.418894067003
moment = 4.8 * (48306.690885589 + 41.4 * 255.043136775955)
force = load/2 + moment/48.1
check(force, q["upper"])
check(load-force, q["opposite"])
stress = (load*233/4 + moment/2)/(21*16**2/6)
check(stress, q["bridge_MPa"])
print(f"Combined x4.8 lip {force:.2f} N, opposite {load-force:.2f} N, bridge {stress:.2f} MPa")

# End-to-end timing. A delayed step brake and rate-independent fault.
J=.028
trip=(16+15+10)*.001+60/16384
lag=trip+.023
P=.06*4.085235735*.012504
def distance(D,u,amp=1):
    v=math.pi/30
    first=v*lag+(.21*lag**2/2+D*u*(lag-u/2)+P*amp*(lag-.0015))/J
    v+=(.21*lag+D*u+P*amp)/J
    brake=.882-.21-(D if u==lag else 0)
    return 1+math.degrees(first+J*v*v/(2*brake))
slip=distance(.2,lag)
jam=distance(2.157463,trip)
assert round(slip,2)==6.21 and round(jam,2)==32.43
print('Sustained slip %.3f deg, monitored seizure %.3f deg'%(slip,jam))
for q in records("cutoff47.csv",432):
    if (q['drive'],float(q['J']),float(q['rpm']))!=('priorJam',.028,1):continue
    amp={'off3':1,'heavy':1.55,'upper':1.85}[q['mode']]
    check(distance(2.68,float(q['ideal_ms_cap1000'])/1000,amp),10)
    print('2.68 Nm',q['mode'],'ideal extinction %.4f ms'%float(q['ideal_ms_cap1000']))
for q in records('power47.csv',162):
    base=10.1+(.72+float(q['mon'])+6*{'limiting':.09,'waiting':0,'jam':.36}[q['mode']])/.85
    check(base+11.4/(float(q['Rmul'])*.85),q['pickup'])
    check(base+5,q['charge5'])
    if (float(q['mon']),float(q['Rmul']),float(q['V']))==(6.16,1.,24.):
        print(q['mode'],'pickup %.3f W, capped charge %.3f W'%(float(q['pickup']),base+5))
for q in records('cost47.csv',6):
    if q['option']=='Y':
        ref=sum(float(q[z]) for z in ['support','yaw','head','audio'])
        check(ref,q['reference'])
        assert abs(ref+sum(float(q[k])for k in ('material','freight','tax','paid'))-float(q['partial_assembled']))<.005
        print('Moving estimate',q['case'],q['partial_assembled'],'USD plus',q['EUR'],'EUR',q['MYR'],'MYR and',q['unknown'],'unpriced rows')
