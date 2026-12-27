# SPDX-License-Identifier: MIT
"""Offline L50 angle and capture checks. Pass the L50 study directory."""
from pathlib import Path
import csv
import hashlib
from math import degrees, radians, pi, sqrt, hypot, isclose
import sys


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def equal(field, value):
    require(field == '' if value is None else isclose(float(field), value, abs_tol=1e-8),
            (field, value))


def table(name, digest):
    raw = (Path(sys.argv[1])/name).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, name + ' changed')
    rows = list(csv.DictReader(raw.decode().splitlines()))
    require(all(r['release'] == '0' for r in rows), 'scope')
    return rows


stop = table('stop50.csv','1a16f47bbf431b28f5378d35cbc42ee87a08235529d0ae20a7c502aa1dc736c5')
loss = table('loss50.csv','43d74a021c7458eb47d0bddd39a3dd62074b71be5df7837b4dda86cbdb8316a2')
require((len(stop),len(loss)) == (1152,162), 'row counts')


def replay(row, override=None):
    # Integrate angular impulse directly using delayed torque steps. With positive
    # drive and external moments the velocity is concave until its first zero.
    J, rpm, load, pulse, width, drive, cut, lag, B = (
        float(row[k]) for k in 'J rpm load pulse pulse_ms drive cut lag brake'.split())
    w0 = rpm*pi/30
    delay = lag/1000 if override is None else override
    steps = [(0, load+drive+pulse), (width/1000, -pulse), (delay,-B)]
    if cut >= 0:
        steps.append((cut/1000, -drive))

    def speed(t):
        return w0 + sum(q*max(t-a,0) for a,q in steps)/J

    def angle(t):
        return w0*t + sum(q*max(t-a,0)**2 for a,q in steps)/(2*J)

    margin = -sum(q for a,q in steps)
    if speed(10) > 0:
        return margin, (None,)*5
    lo, hi = 0., 10.
    for _ in range(55):
        t = (lo+hi)/2
        if speed(t) > 0:
            lo = t
        else:
            hi = t
    peak = max(speed(a) for a,_ in steps if a <= hi)
    return margin, (1+degrees(angle(hi)), hi*1000, B*(angle(hi)-angle(delay)),
                    peak*30/pi, J*peak**2/2)


finite = passed = 0
cases = {}
for r in stop:
    key = (r['event'], r['case'], float(r['J']), float(r['rpm']))
    margin, values = replay(r)
    equal(r['residual'], margin)
    for k,v in zip('angle t_ms brake_J rpm_peak energy'.split(),values):
        equal(r[k],v)
    ok = values[0] is not None and values[0] <= 10 and margin > 0
    equal(r['screen'], int(ok))
    finite += values[0] is not None
    passed += ok
    cases[key] = values[0]
require(len(cases)==1152 and (finite,passed)==(672,469), 'stop grid')
print(f'L50 stop: {finite}/1152 finite in 10 s, {passed} inside 10 deg, all rows matched.')

# Delay reserve for the worst upper pulse with the assumed hot output torque.
r = max((q for q in stop if q['event']=='upper' and q['case']=='hot'),
        key=lambda q: float(q['angle']))
equal(r['brake'], 2.7*.90*.70)
equal(r['drive'], 300*9.80665e-5*93/8)
equal(r['lag'], 65+60000/(16384*float(r['rpm'])))
equal(r['pulse'], 4.085235735*.06*.012504*1.85/.003)
a,b = 0.,.2
for _ in range(50):
    t=(a+b)/2
    if replay(r,t)[1][0] <= 10:
        a=t
    else:
        b=t
print(f"Upper hot: J={r['J']}, {r['rpm']} rpm, {float(r['angle']):.4f} deg,"
      f" only {a*1000-float(r['lag']):.3f} ms additional ideal step delay.")
# At 4.95 Nm sustained, motor off, prior 1 degree used, no reaction until engagement.
J,w,F = .037506465,1.204*pi/30,4.95
deadline = 2*radians(9)/(sqrt(w*w+2*F*radians(9)/J)+w)
print(f'Severe: {1000*deadline:.3f} ms exhausts 9 deg before braking at 1.204 rpm, J={J}.')
require(all(v is None for k,v in cases.items() if k[1]=='shaftBroken'), 'lost shaft')

# Orthogonal corner group, half-spacing 14 x 125 mm. Remove one corner:
# two signed reactions are P/2 +/- M_axis/(2*half_spacing), the third has
# no centered-load contribution. Losing a complete rail leaves rank two.
def support(P, M, lost):
    radial = M*hypot(1/14,1/125)
    if lost==0:
        return (P+radial)/4
    if lost==1:
        return max(P/2+M/28, radial/2)
    require(lost==2,'missing rail')
    return None


def strip(P, M):
    return ((P*250/4+M/2)/(30*14**2/6), P*250**3/(4*69000*30*14**3))


base = {r['event']:(float(r['N']),float(r['M'])*1000) for r in loss
        if r['mult']=='1' and r['impact']=='quasi' and r['lost']=='0'}
P0,M0 = base['combined']
# L50 inputs_load44 combined challenge, transferred 158.7 mm.
equal(P0,220.41889406700298)
equal(M0,48306.69088558905+255.04313677595525*158.7)
weight = 4.085235735*9.80665
for r in loss:
    P,M = base[r['event']]
    factor = float(r['mult'])
    if r['impact'] != 'quasi':
        crush = {'soft':.2,'hard':.02}[r['impact']]
        P = 2*(P + weight*.8/crush)
    P,M = factor*P, factor*M
    equal(r['N'], P)
    equal(r['M'], M/1000)
    equal(r['link'], support(P,M,int(r['lost'])))
    bending, sag = strip(P,M)
    equal(r['stripMPa'], bending)
    equal(r['stripDz'], sag)

# Additional conditional bound: replace gravity-only free-drop work with work
# of the full axial resultant throughout 0.8 mm. Do not add weight twice.
print('L50 catch: 162/162 load transformations, reactions and strip screens matched.')
for label,force in [('gravity',weight),('sustained axial',P0)]:
    N = 2*(P0+force*.8/.02)
    stress,delta = strip(N,M0)
    print(f'Combined x1, 0.02 mm crush, {label} drop work: 3-anchor peak '
          f'{support(N,M0,1)/1000:.3f} kN, strip {stress:.1f} MPa, {delta:.3f} mm.')
print('Single rail deficient. Catch does not arrest shaft loss. Conditional model only.')
