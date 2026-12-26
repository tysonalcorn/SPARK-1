"""S51 and EE53. Equilibrium bounds only. Units mm, N, kg."""
from pathlib import Path
from csv import DictReader
from math import sqrt,hypot,sin,cos,tan,radians
from itertools import product
import sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../S51/studies/s51')
def table(name):
    with (base/name).open() as f: return list(DictReader(f))
poses=[r for r in table('out/cross53.csv') if r['placement']=='reference' and float(r['unit'])==5]
# Missing FR. Limiting segment MR(37.5,-222) to FL(176,236).
k=138.5/458
R=63.5
d=6.35+R-sqrt(R**2-(31.75/2)**2)
q=sqrt((R/(R-d))**2-1)
# f,m,r denote axle fractions. f=(202+x-239.5*m)/378. r=1-f-m.
# For rear climb minimize deficit 1.5*(q*r+.07)-.6*f over m >=0.
slope=.6*239.5/378-1.5*q*138.5/378
assert slope>0
xmin=378*(1.5*q+.105)/(.6+1.5*q)-202
print('rear lip depth mm, edge ratio, deficit slope, minimum nominal X mm at +/-24',d,q,slope,xmin+24)
for state in ('park_test','reach500'):
    r=next(t for t in poses if t['load']==state)
    m,x,y,z=(float(r[i]) for i in ('pkg','x','y','z'))
    b=37.5+(y-24+222)*k
    limit=(b-x-24)/z
    xmax=b-24-.1*z
    print(state,'adverse FR limit g, margin at .10g mm, maximum nominal X mm',limit,(limit-.10)*z/hypot(1,k),xmax)
    if state=='park_test':
        assert xmax<xmin+24
        # Favorable bound with zero middle load. Even tuning pitch response cannot change the equations.
        for X in (x,xmax):
            f=(202+X-24)/378
            print('nominal X, worst-X minimum grip, force deficit N',X,1.5*(q*(1-f)+.07)/f,(1.5*(q*(1-f)+.07)-.6*f)*m*9.80665)
        T=m*9.80665*.1
        print('equal 5 Nm fully transmitted, force excess N, yaw Nm',10/.0635-T,10/.0635*abs(y-24)/1000)
        print('one-side-only minimum yaw at target N m',T*(222-abs(y-24))/1000)
        print('paired middle only zero yaw at target, adverse Y torques Nm',*[.0635*T*(1+s*(y-24)/222)/2 for s in (-1,1)])
# Bench only. One rail loss at 2g vertical + 1g per horizontal axis.
for t in table('stage/loads.csv'):
    if float(t['lateral_g'])!=1 or t['side_rail_absent']!='1':continue
    F=9.81*float(t['tray_kg'])
    z=4 if t['variant']=='coupon' else 145
    pull=F*((2*96+z)/50.5+(208+z)/187)
    lateral=F*392**3/(4*68900*25.25*4.55**3)
    assert abs(pull-float(t['seat_pull_N']))<1e-5 and abs(lateral-float(t['lateral_mm']))<1e-5
    print(t['variant'],'pull N, lateral mm',pull,lateral)
for arm in (95,117.5):
    ok=0
    for dx,dy,a in product([0,.5,1.5,3], [0,.5,1.5,3], [.1,.5,1,2,4]):
        c,s=cos(radians(a)),sin(radians(a))
        ok+=dx+arm*(1-c)+12.7*c+24*s<15.5 and dy+(arm+12.7)*s+24*c<29
    print('key lever mm, prism count /80',arm,ok)
# Example shank fit after coarse key insertion, no tie misalignment otherwise.
print('0.5 mm translation, key X reserve and centered shank reserve mm',15.5-12.7-.5,.4-.5)

