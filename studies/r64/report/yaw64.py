# SPDX-License-Identifier: MIT
"""Offline L40 checks. Argument is the extracted study directory."""
import csv
from decimal import Decimal as D
from hashlib import sha256
import io
import math as m
from pathlib import Path
import sys

pins = {
    "BOM40":"ea20aba25dfe9d588d5088b059b47f7f787cbbc7c44edd9632f4f974f1b90eb9",
    "lots40":"36073512760e27b58e9f1025c72a345c815e1108ae7b446033c10ce36740ccd5",
    "paired39":"ee07182e3078c8390bd515891110d4d31034b4672a535418d8396d5f7930d2b0",
    "post40":"acd8f2b0574ee03049d1b7c80c2fc5af054a616042e956507be4b7e918269f26",
    "service40":"5a34cc7a77a4c618b9a36e4ee78355ad814a9bfffa9aa359cacae6761e7553f2",
    "sweep40":"8b6cda50a590ba670cb7e94781023a39470a30b3f36b4a9d0fedea9844259e41",
    "mass40":"e3b4bd09698f17ac5c717a8d8883de658e2c2adfcf15d9128943b98cabe9ae52"
}
tables = {}
for key, digest in pins.items():
    if key=='paired39' and not (Path(sys.argv[1])/'paired39.csv').exists():
        # Immutable R63/L39 paired39.csv. Only the seven challenge values used here.
        tables[key]=[{'share': '1.0', 'mode': 'challenge', 'inertia': '0.03742745131044122', 'assist': '3.1889075797793853', 'Fr': '255.04313677595525', 'Fa': '220.41889406700298', 'M': '47.51605716158359'}]
        continue
    data = (Path(sys.argv[1])/(key+'.csv')).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError('L40 input mismatch ' + key)
    tables[key] = list(csv.DictReader(io.StringIO(data.decode())))

print("R64 L40 | Six local inputs and one R63 inherited row. Digital screens only.")
h, = [r for r in tables['paired39'] if r['share']=='1.0' and r['mode']=='challenge']
# Station 1 lost. Axial reactions from signed moments. Each remaining
# active wall has displacement normal*(gap + reaction/stiffness).
r = 95.5
x, y = 30/r, 40/r
a, b = m.sqrt(1-x*x), m.sqrt(1-y*y)
normals = [(-x,-a),(x,-a),(y,b)]  # station 0,2,3
def shear(scale, lower):
    angle = m.radians(11 if lower else -22)
    c, s = m.cos(angle), m.sin(angle)
    f = scale*float(h['Fr'])
    z = -scale*float(h['Fa'])
    moment = (scale*float(h['M'])*1000+3.1*f)/r
    p3 = (moment*s+a*z)/(b+a)
    p2 = ((moment*c-y*p3)/x+z-p3)/2
    walls, k = ((0,.8,.8),15000) if lower else ((-.5,.5,1.1),3000)
    active = [(u,v,g) for (u,v),g in zip(normals,walls) if g]
    A = sum(u*u for u,v,g in active)
    B = sum(u*v for u,v,g in active)
    C = sum(v*v for u,v,g in active)
    X = f*c/k+sum(u*g for u,v,g in active)
    Y = f*s/k+sum(v*g for u,v,g in active)
    dx, dy = (C*X-B*Y)/(A*C-B*B), (A*Y-B*X)/(A*C-B*B)
    q = [k*(u*dx+v*dy-g) for u,v,g in active]
    if any(w[2]*load<0 for w,load in zip(active,q)) or (lower and abs(x*dx+a*dy)>.8):
        raise ValueError('inconsistent unilateral contact')
    p, t, radial, offset, length, pitch = ((p3,b,q[-1],125,211.4,48) if lower
        else (p2,a,q[-2],90,29.4,18))
    couple = (r*t-offset)*p+length*t*radial
    return m.hypot(abs(t*radial)/2+abs(couple)/pitch,p/2)

for factor in (4.8,7):
    force = shear(factor,True)
    row, = [t for t in tables['post40'] if t['i']=='3' and t['z']=='716' and float(t['load'])==factor]
    if abs(force-float(row['shear']))>1e-4:
        raise ValueError("Post witness changed")
    print(f"{factor:g}x, distinct azimuths: upper {shear(factor,False):.1f} N vs 5450 N, lower {force:.1f} N")
    print(f"  Weak land / one wall {force/float(row['area_min']):.1f}/{force/(9.98*1.5):.1f} MPa. Land needed at 120 MPa: {force/9.98/120:.3f} mm")
print(f"48 mm matched lower bores, 0.01 mm position error: remaining skew {m.degrees(2*m.asin((.025-.01)/96)):.4f} deg")

# End-of-ramp speed and distance followed by constant deceleration.
J = float(h['inertia'])+13.964e-6+m.pi/32*7850*(.012**4*.043+.0127**4*.2097)
assist = float(h['assist'])
twist = m.degrees(32000*(43/12**4+209.7/12.7**4)/(m.pi*79000))
def travel(T, failed=False, fixed=False, rpm=5.4, drive=1.96133):
    t, ramp = .040,.019
    pulse = t if failed else .017
    omega = rpm*m.pi/30
    v = omega+(assist*t+drive*pulse-T*ramp/2)/J
    d = omega*t+(assist*t*t/2+drive*pulse*(t-pulse/2)-T*ramp**2/6)/J
    net = T-assist-(drive if failed else 0)
    if net<=0:
        return m.inf
    if v<0:
        raise ValueError('Stop during ramp not covered')
    return .4+twist*(4 if fixed else T)+m.degrees(d+J*v*v/(2*net))

print(f"4 Nm at 21+19 ms: {travel(4):.3f} deg jam, {travel(4,rpm=.5,drive=.5):.3f} deg slow, {travel(4,True)} deg isolation lost")
for failed in (False,True):
    bounds=[]
    for fixed in (True,False):
        lo,hi = 4.,13.
        for _ in range(52):
            mid=(lo+hi)/2
            if travel(mid,failed,fixed)>10:
                lo=mid
            else:
                hi=mid
        bounds.append(hi)
    print(f"Isolation lost {failed}: 10 deg torque with fixed / scaled shaft twist {bounds[0]:.3f}/{bounds[1]:.3f} Nm")
R = 46.45*.92*(1-.00393*40)
V = m.sqrt((25-8/.8)*.88*R)
print(f"Cold 22.7 V staged pickup {10+22.7**2/(R*.88):.3f} W. At 25 W: coil max {V:.3f} V, span above 21.6 V {V-21.6:.3f} V")

for phases in [('bench','frame_bit','top_bit'),('closed','frame_late','top_late')]:
    rows=[t for t in tables['service40'] if t['stage'] in phases]
    print(f"Driver conflicts {phases[0]} group: {sum(int(t['hits'])>0 for t in rows)}/{len(rows)}")
for case in ('nom','R63'):
    rows=[t for t in tables['sweep40'] if t['case']==case]
    print(f"Sweep {case} overlaps {sum(float(t['mm3'])>0 for t in rows)}/{len(rows)}")
for row in tables['mass40']:
    if row['case']=='catch' and row['pose']=='park':
        print("Parked %s %.3f kg, delta %+.3f kg" % (row['version'],float(row['kg']),float(row['net'])))
costs={}
items=[t for t in tables['BOM40'] if t['scope']!='excluded']
for t in items:
    if t['extended']=='TBD':
        continue
    lot=D(t['unit_or_lot'])*int(t['order_qty'])
    if lot!=D(t['extended']):
        raise ValueError(t['item'])
    costs[t['currency']]=costs.get(t['currency'],0)+lot
print(f"Stock USD {costs['USD']:.2f} plus EUR {costs['EUR']:.2f}, {sum(t['extended']=='TBD' for t in items)} open lines")
for tier,rate in [('lean',60),('mid',90),('high',120)]:
    hours,other=[sum(int(t[tier+'_'+suffix]) for t in tables['lots40']) for suffix in ('h','cost')]
    print(f"{tier} stationary USD {costs['USD']+other+hours*rate:.2f} plus EUR lot, {hours} shop hours")
