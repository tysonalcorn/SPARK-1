# SPDX-License-Identifier: MIT
"""Offline L44 support and access checks. Supply one directory of original CSVs."""
from pathlib import Path
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan
import csv
import sys


def read(stem):
    with (Path(sys.argv[1])/(stem+'44.csv')).open(encoding='utf-8-sig', newline='') as f:
        out = list(csv.DictReader(f))
    assert out and all(v['release']=='0' for v in out)
    return out


parts = read('parts')
assert len(parts)==len(set(p['id'] for p in parts))==20
mass = 0
for p in parts:
    m = {'6061':2.7e-6, 'steel':7.85e-6, 'steel-set':0., 'in-set':0.}[p['mat']]
    value = m*float(p['mm3']) + .016*(p['mat']=='steel-set')
    assert abs(value-float(p['kg'])) < 1e-8
    mass += value

# cad44.retire selection from parts41 (38 positive lid/M5lid/web items)
# and parts42 (all 34 additions). Baseline hosts already carry L42.
delta = mass - .4300028851915302 - 1.3592736392679292
print(f'Stationary kit {mass:.6f} kg. Delta vs L42 {delta:+.6f}, vs L43 {delta-.2485913534833264:+.6f} kg')
for name,old in [('G64 travel',126.84626946),('S62 UR',121.19504529),('S62 CR',129.58319256)]:
    print(f'{name} parked estimate {old+delta:.3f} kg')

# A lost corner leaves two stations on a diagonal through the centre.
# Project the overturning moment onto that line to solve the third force.
u = 62/95.5
v = sqrt(1-u*u)
def peak(r,fa,m):
    return max(m/(2*r*u*v), .5*(fa+m/(r*u)), .5*(fa+m/(r*v)))

inputs = {row['event']:row for row in read('inputs_load')}
events = [q for q in read('envelope') if q['case']=='legacy' and q['support']=='lost']
assert len(events)==len(inputs)==9
for q in events:
    t = inputs[q['event']]
    fa,mo,k = float(t['Fa']),1000*float(t['M']),float(q['mult'])
    F = k*peak(90,fa,mo)
    pin = F*(1+11.3/10.2)
    # Their 1-degree sampling versus this continuous-azimuth envelope.
    assert abs(pin/float(q['pin'])-1)<.00005
    assert abs(F/float(q['uplift'])-1)<.00005
    if t['event']=='combined':
        favorable = peak(98.5,fa,mo)*(1+7.5/11.4)
        rating = float(q['pin'])+float(q['fork_residual'])
        print(f'Combined x{k} pin {pin:.1f} N vs sampled {float(q["pin"]):.1f} N')
        print(f'Optimistic lever {k*favorable:.1f} N vs reference {rating:.1f} N, crossing at {rating/favorable:.3f}x')
        toe = pin-F
        print(f'Assumed pin point bending stress {32*pin*9/4/(pi*6**3):.1f} MPa')

# Clip a rectangular heel face to the rotated 5.6-wide claw footprint
# in the local radial/tangential frame. Origin = M6 axis at R106.
def land(deg):
    a = radians(deg)
    c,s = cos(a),sin(a)
    poly = [(8.9,-4.4),(13.4,-4.4),(13.4,4.4),(8.9,4.4)]
    for nx,ny,h in [(c,s,11.4),(-c,-s,11.3),(-s,c,2.8),(s,-c,2.8)]:
        clipped = []
        for (x,y),(X,Y) in zip(poly,poly[1:]+poly[:1]):
            d = nx*x+ny*y-h
            D = nx*X+ny*Y-h
            if d<=0:
                clipped.append((x,y))
            if (d<=0)!=(D<=0):
                f = d/(d-D)
                clipped.append((x+(X-x)*f,y+(Y-y)*f))
        poly = clipped
    return abs(sum(x*Y-X*y for (x,y),(X,Y) in zip(poly,poly[1:]+poly[:1])))/2

for a in (0,5,10,15,30,35):
    area = land(a)
    print(f'Fork indexing {a:2} deg: projected land {area:.3f} mm2, held toe load {toe/area:.1f} MPa')
# Vertical take-up of pin in fork and claw, then claw tilt to low heel.
angle = asin((5.6+.16+.12)/hypot(11.4,5.6))-atan2(5.6,11.4)
gap = 1.2+.12+7.5*tan(angle)-5.6*(1/cos(angle)-1)
print(f'Heel contact {degrees(angle):.4f} deg, outer shelf take-up {gap:.4f} mm')
print(f'Linear impact at 1 mm stroke {2*(1+gap):.3f}x, ideal stroke for reference {gap/(rating/favorable/2-1):.3f} mm')

service = read('service')
for stage,expect in [('main_early',14),('main_closed',14),('foot_early',8),('foot_closed',8),
                     ('fork_screw',4),('pin_closed',4),('cotter_pre_1',4),('cotter_pre_-1',4),
                     ('cotter_late_1',4),('cotter_late_-1',4),('claw_in_',64),
                     ('offset_0.05',4),('offset_0.1',4)]:
    group = [s for s in service if s['stage'].startswith(stage)]
    assert len(group)==expect
    print(f"{stage} blocked {sum(int(s['hits'])>0 for s in group)}/{len(group)}")

brake = read('brake')
for tag in ('60','70'):
    group = [r for r in brake if r['size']==tag]
    face, = [r for r in group if r['part']=='at_disk_l2']
    bridge = [r for r in group if r['part']=='OD_at_bridge']
    assert len(bridge)==4 and not any(int(r['hits']) for r in bridge)
    print(f"Size {tag}, clear OD gauges {len(bridge)}, disk datum hits {face['hits']}, {float(face['mm3']):.1f} mm3")

# L43 imposed high-torque event with the current L44 eccentricity.
# Ideal step after detection + release, no allowance for torque ramp.
J = .03749724670332
T = float(inputs['combined']['Fr'])*float(inputs['combined']['e_mm'])/1000
omega = 5.4*pi/30
for drive in (0,4.95):
    cut = .010
    for t in (.024,.034,.044,.054):
        w = omega + (T*t+drive*cut)/J
        drift = omega*t+(T*t*t+drive*cut*(2*t-cut))/(2*J)
        remaining = radians(9.6)-drift
        need = T + J*w*w/(2*remaining) if remaining>0 else float('inf')
        print(f'{drive:.2f} Nm motor for 10 ms, {1000*t:.0f} ms plateau: {need:.3f} Nm ideal minimum')
