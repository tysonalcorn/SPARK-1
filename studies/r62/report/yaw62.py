# SPDX-License-Identifier: MIT
"""Offline R62 L38 checks. Argument is the study directory or study ZIP."""
import csv
import hashlib
import io
import math
from pathlib import Path
import sys
import zipfile

root = Path(sys.argv[1])
hashes = {
    'loads': 'bc2047e2fbd23b1fc54eb24d002aa879874b59b8ca7786a19a905f3bac8e9bb6',
    'deadline': '868e5cc67a675b59a3b3aa0a5dd056818fe33ff780d9148d0c07f380f9cc004b',
    'branch': 'e2b5f45e07cd132bad8e282dc851b3e879d267db579ec7a59e39563671e50439',
    'closing': '0bd5fca4f8ea6f6a40b1cf098d6957b258ab073dc93bafb189f47191252bd411',
    'BOM': '9baee9792d43834dd76e7a584da3563a887c76ab28b2b75a1e91b118f6d29161',
    'mass': 'a98b2d26434b007ecfdea866dd73b7a45bc2a73664e1971d9a42fb4e10924921',
}


def rows(k):
    file = k + '38.csv'
    if root.is_dir():
        data = (root / file).read_bytes()
    else:
        with zipfile.ZipFile(root) as z:
            name, = [x for x in z.namelist() if Path(x).name == file]
            data = z.read(name)
    if hashlib.sha256(data).hexdigest() != hashes[k]:
        raise ValueError(file)
    return list(csv.DictReader(io.StringIO(data.decode('utf-8'))))


def close(a, b):
    if abs(float(a) - float(b)) > 1e-6:
        raise ValueError((a, b))


r, = [r for r in rows('loads') if r['variant'] == 'annuli' and r['share'] == '0.5']
J, assist, F, M = map(float, (r['J'], r['assist'], r['fa_N'], r['tilt_Nm']))
close(float(r['ring_stock_kg']), 3*math.pi*.007*2700*(.0888**2-.048**2))


def angle(torque, rpm=5.4, lag=.035, rise=.020, cutoff=.030):
    # Integral of constant acceleration, finite motor pulse and a clipped linear ramp.
    def state(t, k):
        drive = 1.96133 * (t**k - max(t-cutoff, 0)**k)
        brake = torque * (max(t-lag, 0)**(k+1) - max(t-lag-rise, 0)**(k+1))
        impulse = (assist*t**k + drive - brake/(rise*(k+1))) / math.factorial(k)
        return rpm*math.pi/30*t**(k-1) + impulse/J
    lo, hi = 0., 1.
    if state(hi, 1) > 0:
        return math.inf
    for _ in range(55):
        t = (lo+hi)/2
        if state(t, 1) > 0:
            lo = t
        else:
            hi = t
    return .4 + math.degrees(state(hi, 2))


print("R62 L38 dual brake comparison only. Annuli, share 0.5, no release.")
print('Guide onset, 17 ms drive, 20 ms onset, 13 ms rise at 5.4 rpm, %.5f deg'%angle(8.8,lag=.020,rise=.013,cutoff=.017))
for row in rows('deadline'):
    if row['variant'] != 'annuli':
        continue
    rise, cut = {'guide': (.013,.017), 'relay': (.013,.020),
                 'hot_sensitivity': (.020,.030), 'motor_stuck': (.013,2.)}[row['timing']]
    T = 11*float(row['active'])*float(row['factor'])
    close(angle(T, lag=float(row['latest_ms'])/1000, rise=rise, cutoff=cut), 10)
    if row['timing'] == 'hot_sensitivity' and T == 22:
        print(f"Two ideal paths, 5.4 rpm: onset margin {1000*(float(row['latest_ms'])-35):.2f} microseconds")
for T in (8.8, 11, 17.6, 22):
    print(f"Hot onset 35 ms, {T:g} Nm, degrees at 0 / 0.5 / 5.4 rpm:",
          ' / '.join(f"{angle(T, rate):.4f}" for rate in (0, .5, 5.4)))
lo, hi = 5., 50.
for _ in range(50):
    mid = (lo+hi)/2
    if angle(mid) > 10:
        lo = mid
    else:
        hi = mid
print(f"Minimum aggregate hot torque for 10 deg at 5.4 rpm {hi:.4f} Nm of 22 ideal")

# Remove (+x,+y). Remaining (-x,-y) axial force = -(Mx/x + My/y)/2
# in the coordinates of the two moment equations. Extremize over all azimuths.
x, y = (.0955*u/math.hypot(62,116) for u in (62,116))
print(f"Offset {1000*M/F:.2f} mm vs 95.5 mm radius. One corner lost:")
print(f"  compression peak {(F+M/x)/2:.2f} N, opposite reverse peak {M*math.hypot(1/x,1/y)/2:.2f} N")
print(f"Closure collision pairs {sum(int(a['blocks']) for a in rows('closing'))}")

def watts(logic, voltage, R, motor):
    return 2*voltage**2/R/.85 + (motor*6/.8+.72)/.87 + logic/.8


for p in rows('branch'):
    k = int(p['logic'])
    s = p['stage']
    v = dict(limited=13.2, guide=16.8, full=24, cold=24)[s]
    close(p['power'], watts(k,v,61.94*(.92 if s=='cold' else 1),.09))
    close(p['combined_W'], watts(k,24,61.94*.92,.36))
    if s == 'guide':
        print(f"{k} W controls, 16.8 V hold {float(p['power']):.2f} W,"
              f" pickup {float(p['combined_W']):.2f} W vs 25 W")
        # EE60 V1 8 W control overlap, with old 55.675 W branch replaced once.
        v1 = 659.63103731 + (float(p['combined_W']) - 55.675)/(.84*.94)
        volt = (44 + math.sqrt(44**2-4*.2*v1))/2
        print(f"  44 V / 200 mOhm V1 {v1:.2f} W, {volt:.3f} V, {v1/volt:.3f} A")
limit = (25-watts(8,0,1,.09))*.85/(2*(.7*.39)**2)
print(f"8 W controls, 0.7 rated current target caps coil R at {limit:.2f} ohm"
      f" vs nominal 61.94 ohm. At 16.8 V, +8% R gives {16.8/(61.94*1.08)/.39:.3f} rated current.")

delta = sum(float(p['group_delta_g']) for p in rows('BOM')
            if p['group_delta_g'] not in ('TBD','included'))/1000
for p in rows('mass'):
    close(float(p['C37_sensitivity_kg']) + delta, p['rejected_partial'])
    if 'X' in p['basis']:
        print(f"{p['basis']} trim {float(p['trim_only']):.4f} kg,"
              f" dual partial {float(p['rejected_partial']):.4f} kg,"
              f" margin after reversing 8.415 kg credit {128-float(p['rejected_partial'])-8.415:.4f} kg")
