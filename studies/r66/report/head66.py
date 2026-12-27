# SPDX-License-Identifier: MIT
"""Offline L43 sensitivity. Supply the directory holding the original parts43.csv."""
import csv
from hashlib import sha256
from math import degrees, pi, radians, sqrt, tan
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Supply the L43 CSV directory")
root = Path(sys.argv[1])
p = root/'parts43.csv'
digest = sha256(p.read_bytes()).hexdigest()
print('R66 digital support review, parts43 SHA256',digest)
if digest!='088f0e73c203110a60c44a5c54ec5452aeb6a5ca9409f9eaecbd6f47c68ddf82':
    raise ValueError('Different L43 parts revision')
with p.open(encoding='utf-8-sig', newline='') as stream:
    rows = list(csv.DictReader(stream))
plus, minus = [{r['id']:r for r in rows if r['op']==s} for s in ('add','remove')]
assert len(plus)==53 and len(minus)==29 and len(rows)==82
def kg(rows):
    return sum(float(v['kg']) for v in rows)
def bounds(name):
    return list(map(float,plus[name]['ext'].split()))

# S60 retains K39. P39 added/removed groups from pairmass39, previous
# jaw/lid mass from mass39 (7075), also parts41 rows marked drop.
p39 = 2.0351081909190256 - 2.7832300974287945
jaw_old = 4*(.10691456946205691 + .019222936006285815)
replace = kg(r for k,r in minus.items() if k.startswith(('jaw_', 'lid_')))
sraw = kg(plus.values()) - kg(minus.values()) + p39
s = sraw + replace - jaw_old
print(f'K39 delta raw {sraw:+.6f}, old mass adjustment {replace-jaw_old:+.6f}, corrected {s:+.6f} kg')
print(f'S60 core and option parked {116.511316443+s:.6f} / {131.847550579+s:.6f} kg')

# G63 already carries L42. Remove 97 positive parts41/parts42 lines after
# excluding superseded jaw_ and retained cross_, railbolt_, backing_.
prior = 2.40204730255544
posts = kg(r for k,r in minus.items() if k.startswith('G60_C30_post_'))
g = kg(plus.values()) - posts - prior
# Second path adds net rail change (L41 cross/support versus former ribs)
# to the corrected S60 change and subtracts the L42 package already present.
assert abs(g - (s + .2565429685697316 - .8884663486479961)) < 1e-6
print(f'G63 delta {g:+.6f} kg, parked travel/work {117.28171756+g:.6f}/{119.19625439+g:.6f} kg')
x,y,z,X,Y,Z = bounds('leg43_3')
pitch = float(plus['top43_M5_1_3']['x']) - float(plus['top43_M5_0_3']['x'])
tip = bounds('bolt43_0_3')[0]
print(f'Leg envelope {X-x:.2f} x {Y-y:.2f} x {Z-z:.2f} mm. M5 pitch {pitch:.2f} mm')
print(f'M6 available nominal overlap {34.7-tip:.2f} mm, blind depth spare {tip-22.5:.2f} mm')
print(f'Blind cheek after hypothetical 118 degree, 5 mm pilot point {22.5-x-2.5/tan(radians(59)):.3f} mm')

# L39 share 1 challenge, transfer 3.1 mm to R39 catch plane per L42.
# Three signed axial reactions at (+/-a,+/-b). After one loss, taking
# moments about the surviving diagonal removes the other two reactions.
lever = .0955
u = (X+x)/2000/lever
v = sqrt(1-u*u)
M = 47.51605716158359 + 255.04313677595525*.0031
force = M/(2*u*v*lever)
print(f'R95.5 station-center model, opposite jaw {force:.1f} N before impact')
for gap,stroke in [(1.1,.8),(1.82,.4)]:
    factor = 2*(1+gap/stroke)
    print(f'Gap/stroke {gap}/{stroke} mm. Axial {force*factor:.1f} N, equal M5 share {force*factor/2:.1f} N before prying')

# Analytic impulse to the instant of full brake torque. Conditional cut
# removes all drive torque at t=cut, before the defined brake plateau.
J = .03742745131044122 + 12.2e-6 + sum(
    pi*7850*L*(r**4-.0095**4)/2 for r,L in [(.0175,.0228),(.025,.007),(.013,.002)])
assist = .001*51.079356081984024*4.5*9.81*sqrt(2)
def angle(B, delay, cut, drive):
    if B<=assist:
        return float('inf')
    w = 5.4*pi/30
    speed = w+(delay*assist+cut*drive)/J
    drift = w*delay+(.5*assist*delay**2+drive*cut*(delay-cut/2))/J
    compliance = 32000*B*22.8/(pi*(35**4-19**4)*79000)
    return .4 + degrees(drift+.5*J*speed**2/(B-assist)+compliance)
for B in (5.49,4.0):
    for onset in (.024,.033):
        # Single shorted lead, other interrupt clears by 10 ms.
        a = angle(B,onset,.010,1.96133)
        zero = angle(B,onset,.010,0)
        lo,hi = 0.,5.
        for _ in range(55):
            mid = (lo+hi)/2
            if angle(B,onset,.010,mid)>10:
                hi = mid
            else:
                lo = mid
        lim = f'{lo:.3f} Nm' if zero<=10 else 'no feasible nonnegative drive'
        print(f'{B} Nm at {1000*onset:.0f} ms, zero/10 ms jam {zero:.3f}/{a:.3f} deg, 10 ms cap {lim}')
# L42 electrical target with low coil resistance, including monitoring.
R = 48*.93*(1-.00393*20)
for V,I,eta in [(3.4,.15,.82),(3.56,.15,.70),(3.56,.18,.70)]:
    P = 10 + .72/.85 + .1 + 22.15**2/(.90*R) + V*I/eta
    print(f'Drive {V} V {I} A at {eta:.2f}, branch {P:.3f} W, 48 V extra idle budget {(25-P)*1000/48:.2f} mA')

# In a frictionless rigid cap with point axial screws, take moments about
# its far edge. The outermost possible shelf contact minimizes the demand.
heel = bounds('cap43_3')[4]
axis = float(plus['top43_M5_0_3']['y'])
q = sqrt(98.5**2-(1000*lever*u)**2)
mult = (heel-q)/(heel-axis)
critical = 2*8230/(force*mult)
print(f'M5 cap, centerline shelf outer limit y {q:.3f} mm, axial multiplier {mult:.3f}')
print(f'At least one screw takes {force*mult*4.75/2:.0f} N nominal and {force*mult*11.1/2:.0f} N adverse in point model')
print(f'Both under 8.23 kN requires ratio below {critical:.3f}, stroke at least {1.82/(critical/2-1):.3f} mm at 1.82 mm gap')

# L42 support prices only for the common P39 set. Electronics separate.
shared = 2*22.43 + 17.31 + 3.17
drive = sum((29.95,10.95,8.94,.17,8.77,2.66,.48,5.99,4.46))
print(f'Common P39 reference USD {shared:.2f}, separate inherited yaw reference USD {drive:.2f}, incomplete')

# Four repeated tools, identical application points before/after closure.
service = root/'service43.csv'
with service.open(encoding='utf-8-sig', newline='') as stream:
    seq = list(csv.DictReader(stream))
for early,late,n in [('cap_before','cap_late',8),('screw_pre','screw_closed',8),
                     ('driver_pre','driver_closed',8),('bearing_early','bearing_closed',14)]:
    a,b = [{r['part']:int(r['hits']) for r in seq if r['stage']==s} for s in (early,late)]
    assert len(a)==n and a.keys()==b.keys() and not any(a.values()) and all(b.values())
    print(f'{early}: {n} clear, all blocked at {late}')

# Independent impulse calculation on the full L43 fault matrix. The
# source uses a tiny torque ramp. Our plateau approximation neglects it.
with (root/'stop43.csv').open() as f:
    runs=list(csv.DictReader(f))
error=[];count=0
for r in runs:
    b,t,j,d,lag=[float(r[k]) for k in ('plateau','T','J','drive','ms')]
    lag/=1000
    cut=float(r['cut'])/1000 if r['cut'] else lag
    remain=b-t-(d if not r['cut'] else 0.)
    if remain<=0:
        assert not r['deg'] and not int(r['screen'])
        continue
    w=5.4*pi/30
    theta=w*lag+(.5*t*lag**2 + d*cut*(lag-cut/2))/j
    final=w+(t*lag+d*cut)/j
    a=.4+degrees(theta+.5*j*final**2/remain)
    assert bool(int(r['screen']))==(a<=10)
    error.append(abs(a-float(r['deg'])))
    count+=int(a<=10)
    if d==4.95 and cut==.010 and lag in (.024,.034) and t>3 and abs(j-.03749724670332)<1e-8:
        print('4.95 Nm for 10 ms, KEB',r['family'],r['case'],'at ms',r['ms'],'angle',round(a,3))
print('response screens',len(runs),'no finite angle',len(runs)-len(error),'within 10 degrees',count,'max absolute difference deg',round(max(error),6))
assert max(error)<.0001
with (root/'demand43.csv').open() as f:
    one=[r for r in csv.DictReader(f) if r['loss']=='single']
for r in one:
    for k in ('V_N','liner_MPa','M5_N'):
        assert abs(float(r[k])-float(r['multiplier'])*float(one[0][k]))<1e-5
    print('L43 one station lost, factor',r['multiplier'],*(k+' '+str(round(float(r[k]),1)) for k in ('V_N','liner_MPa','M5_N')))
