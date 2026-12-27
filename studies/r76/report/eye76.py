# SPDX-License-Identifier: MIT
"""Local solid identities and overtravel tests. No servo or host interface."""
from pathlib import Path
import csv,itertools,sys,math
import cadquery as cq
root=Path(sys.argv[1])
def table(name):
    a=list(csv.DictReader((root/(name+'53.csv')).open()))
    assert a and all(r['release']=='0' for r in a)
    return a
shapes=cq.Shape.importBrep(str(root/'optics53.brep')).Solids()
D={}
for r,b in zip(table('optics'),shapes,strict=True):
    assert b.isValid() and abs(b.Volume()-float(r['mm3']))<1e-5,r['part']
    D[r['part']]=b
assert len(D)==228 and sum(n.startswith('H9_GV_led_') for n in D)==56
print('228 valid local parts including 56 LED envelopes.')
O=(104,5,1054.7)
def yaw(b,d):return b.rotate(O,(104,5,1055.7),d)
def pitch(b,d):return b.rotate(O,(104,6,1054.7),-d)
def blade(b,d):return b.rotate((144.45,5,1066.25),(145.45,5,1066.25),-d)
def overlap(a,b):return a.intersect(b).Volume()
for r in table('witness'):
    a=D[r['first']]; b=D[r['second']]
    if 'AZ' in r['first']:a=yaw(a,float(r['az']))
    elif 'EL' in r['first']:a=pitch(a,float(r['el']))
    else:b=blade(b,float(r['shutter']))
    v=overlap(a,b)
    assert abs(v-float(r['mm3']))<1e-5,(v,r)
print('Rebuilt six positive stop witnesses and one nominal negative witness.')
for which,turn in [('AZ',yaw),('EL',pitch)]:
    a=D['H9_GV_'+which+'_lever']
    for direction in (-1,1):
        b=D['H9_GV_'+which+'_limit_'+str(direction if which=='AZ' else -direction)]
        assert overlap(turn(a,10*direction),b)<1e-6
        assert overlap(turn(a,13*direction),b)>.53
# A zero count of newly tested collisions does not undo a known repeated pair.
for y,p in itertools.product((-13,13),repeat=2):
    moving=pitch(yaw(D['H9_GV_AZ_lever'],y),p)
    carried=pitch(D['H9_GV_AZ_limit_'+str(y//13)],p)
    el=pitch(D['H9_GV_EL_lever'],p)
    assert overlap(moving,carried)>.53 and overlap(el,D['H9_GV_EL_limit_'+str(-p//13)])>.53
print('All four +/-13 degree compound corners hit both axis stops. Zero new hits from a cached pair is not a clear pose.')
for end,sgn,ix in [(0,-1,1),(90,1,0)]:
    disk=D['H9_IR_privacy_disc']
    pin=D['H9_IR_limit_pin_2x4_'+str(ix)]
    assert overlap(blade(disk,end),pin)<1e-6
    low=0.; high=3.
    for _ in range(11):
        mid=(low+high)/2
        if blade(disk,end+sgn*mid).distance(pin)>1e-7:low=mid
        else:high=mid
    print(f'Local shutter stop at {end} degrees. Extra angle to first contact {low:.4f} to {high:.4f} degrees.')
delta=0
for r in table('adjust'):
    change=(D[r['part']].Volume()-float(r['old_mm3']))*float(r['density_g_cm3'])/1000
    assert abs(change-float(r['delta_proxy_g']))<1e-6
    delta+=change
m,=table('mass')
assert abs(float(m['prior_kg'])+delta/1000-float(m['new_proxy_kg']))<1e-7
print(f"Eight revisions total {delta:.5f} g. Revised proxy {float(m['new_proxy_kg']):.6f} kg before harness and installation.")

