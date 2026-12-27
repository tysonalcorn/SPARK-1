# SPDX-License-Identifier: MIT
"""L39 independent bounds. Use an extracted folder of CSVs. Offline only."""
from pathlib import Path
import csv
import hashlib
import io
import math
import sys
import zipfile

hashes = {
    'pairtools': 'f17380d61ec710ea5f20dceb7b692ca9921dd048756abbd6a878454f4d75f4de',
    'state': 'd60215a03052d2d958d10c755e4fa3dcec19103360ce630999b1a0937bcf9ed4',
    'service': 'e24778fcbf6e1ddcc9bc5a2a90a642569276065e8ad7daaeb43b17090a2ee202',
    'mass': 'd363b370385b4f2f9cc464b4a2616fc6bf8dfc3f694bdd8d25f6cfd76d7557b3',
    'power': '80ea78fd7e236fb8dfeb4f60d378eb65f1f7fed1e0125957d3f9178ecad9b364',
    'error': '5f5652bc4405f365d33e223c37a8928eab9287b87da7c06c61c6d272453d769d',
    'customfit': 'e9cfd4091daedcedf5572c44987b4ae90a2172e1d4b3ec79561bbc35ee822aad',
}


def table(key):
    name = key + '39.csv'
    root = Path(sys.argv[1])
    if root.is_file():
        with zipfile.ZipFile(root) as z:
            f, = (s for s in z.namelist() if Path(s).name == name)
            data = z.read(f)
    else:
        data = (root/name).read_bytes()
    if hashlib.sha256(data).hexdigest() != hashes[key]:
        raise ValueError('Input differs: ' + name)
    return list(csv.DictReader(io.StringIO(data.decode())))


def match(a, b):
    if abs(float(a) - float(b)) > 1e-6:
        raise ValueError((a, b))


s, = [r for r in table('state') if r['model']=='challenge' and r['share']=='1.0']
fr, moment, inertia, assist = map(float, (s['fr'],s['chase_M'],s['J'],s['assist']))
match(fr, float(s['m'])*4.5*math.sqrt(2)*9.81)
match(moment, fr*.1786 + float(s['mom_kgmm'])*.001*5.5*9.81)
match(assist, float(s['mom_kgmm'])*.001*4.5*math.sqrt(2)*9.81)
print("R63 L39 digital study. No release.")
# The two adjacent remaining normals oppose each other. Force along the
# perpendicular is borne by the opposite seat alone, independent of their split.
u, v = (n/math.hypot(62,116) for n in (62,116))
q = fr/(2*u*v)
p = moment/.0955/(2*u*v)
bolt = abs(78.4*q-8*p)/11+p/2
print(f"One seat lost, continuous azimuth: opposite axial/radial magnitudes {p:.2f}/{q:.2f} N")
print(f"Foot bolt at 4.8x {4.8*bolt:.1f} N. Proof proxies 8230/13800 N reached at {8230/bolt:.2f}x/{13800/bolt:.2f}x.")
# Conservative tolerance stack. Compare a nominal free gap to zero free gap
# after adverse build tolerances. Impact is an independent undamped proxy.
e, = [r for r in table('error') if r['each_z']=='0.1' and r['fit']=='0.12']
stack = 2*float(e['each_r']) + sum(float(e[k]) for k in ('fit','runout','elastic','thermal'))
match(.8-stack,e['min_r'])
match(.7-stack,e['min_z'])
k = 15000
ceiling = q*((4.8-1)**2-1)/(2*k)
kmax = q*((4.8-1)**2-1)/(2*stack)
print(f"Build stack {stack:.3f} mm. Min axial/radial gap {e['min_z']}/{e['min_r']} mm.")
print(f"Radial single-spring bound: for <=4.8x at {k} N/mm, gap <= {ceiling:.4f} mm.")
print(f"At {stack:.3f} mm gap, k <= {kmax:.1f} N/mm and deflection >= {4.8*q/kmax:.3f} mm.")
print(f"At 0.80 mm and {k} N/mm, peak force ratio {1+math.sqrt(1+2*k*.8/q):.3f}x.")

# First zero speed from integrated acceleration under finite drive pulse,
# sustained assisting torque and ideal linear buildup. No friction credit.
def angle(torque, drive, isolation, rpm=5.4):
    def value(t, n):
        motor = drive*(t**n-max(0,t-isolation)**n)
        brake = torque*(max(0,t-.033)**(n+1)-max(0,t-.043)**(n+1))/(.010*(n+1))
        return rpm*math.pi/30*t**(n-1)+(assist*t**n+motor-brake)/(inertia*math.factorial(n))
    lo, hi = 0., 1.
    if value(hi,1)>0:
        return math.inf
    for _ in range(50):
        t=(lo+hi)/2
        if value(t,1)>0:
            lo=t
        else:
            hi=t
    return .4+math.degrees(value(hi,2))


for label,drive,cut in [('combined',1.96133,.017),('isolation lost',1.96133,2.),('retained drive',4.95,.017)]:
    lo,hi = 0.,100.
    for _ in range(50):
        b = (lo+hi)/2
        if angle(b,drive,cut)>10:
            lo=b
        else:
            hi=b
    print(f"{label}, 33+10 ms, 5.4 rpm: 6/9 Nm = {angle(6,drive,cut):.3f}/{angle(9,drive,cut):.3f} deg, need {hi:.3f} Nm")
print(f"Retained drive from rest with 9 Nm: {angle(9,4.95,.017,0):.3f} deg")
for row in table('power'):
    if row['control']=='8' and row['cycles_min']=='1':
        watts={'90':71.6, '100':83.4}[row['brake']]/.85+(6*.36/.8+.72)/.87+8/.8
        match(watts,row['peak'])
        print(f"Size {row['brake']} model: {watts:.2f} W peak, {(.14*(watts-25)):.2f} J above 25 W")
parts=table('mass')
signed=sum(float(r['kg'])*(1 if r['status']=='study' else -1) for r in parts)
print(f"Capture delta {signed:+.6f} kg, {len(parts)} removed/added occurrences")
fit=table('customfit')
print(f"Custom parked substitutions: {len(fit)} records, {sum(int(r['hits']) for r in fit)} hits in two separate scenes")
a=table('service')
for prefix in ('early_', 'late_', 'top', 'closed', 'lift_'):
    checks=[r for r in a if r['stage'].startswith(prefix)]
    print(f"Legacy service {prefix} obstructed {sum(int(r['hits'])>0 for r in checks)}/{len(checks)}")

tools=table('pairtools')
for phase in ('bench','closed','lower','reservation'):
    checks=[r for r in tools if r['phase']==phase]
    bad=[r['part'] for r in checks if int(r['hits'])]
    print(f"P39 {phase} obstructed {len(bad)}/{len(checks)}", ','.join(bad) or '-')
# Re-evaluate paired cartridge, distinct from the preceding K39 trial.
def extra(name):
    return list(csv.DictReader((Path(sys.argv[1])/(name+'39.csv')).open()))
stock=[r for r in extra('BOM') if r['scope']=='P39 support only' and r['stock_extension']!='TBD']
price=net=0
for r in stock:
    price+=float(r['stock_extension'])
    net+=float(r['installed'])*float(r['stock_lot_price'])/float(r['order_multiple'])
print(f"P39 bearings and locking only {len(stock)} references, purchase USD {price:.2f}, installed {net:.2f}")
parts=extra('pairmass')
removed=sum(float(r['kg']) for r in parts if r['scope']=='removed')
added=sum(float(r['kg']) for r in parts if r['scope']=='added')
print(f"P39 head kg {6.98+signed-removed+added:.5f} incl {added:.5f} less {removed:.5f}, drive and brake missing")
for r in extra('paired'):
    if r['mode']!='challenge':continue
    inertia,assist=map(float,(r['inertia'],r['assist']))
    fr=float(r['kg'])*4.5*math.sqrt(2)*9.81
    fa=float(r['kg'])*5.5*9.81
    M=fr*.1755+float(r['moment_upper_kgmm'])*.001*5.5*9.81
    sf=11000/max(fr+M/.0455,.6*(fr+M/.0455)+.5*fa)
    match(sf,r['static'])
    deg=angle(6,1.96133,.017)
    match(deg,r['hypothetical_6Nm_angle'])
    print(f"P39 rotating share {r['share']} static {sf:.4f}, impact {sf/4.8:.4f}, 6 Nm stop {deg:.5f} deg")
    if float(r['share'])==1:
        q=fr/(2*u*v)
        p=(M+.0031*fr)/.0955/(2*u*v)
        for arm in [78.4,35.]:
            bolt=4.8*(abs(arm*q-8*p)/11+p/2)
            witness=max(float(r1['bolt']) for r1 in extra('support') if float(r1['arm'])==arm and float(r1['factor'])==4.8)
            print(f"P39 arm mm {arm} reported {witness:.2f} N versus continuous {bolt:.2f} N")
            assert abs(witness-bolt)<1

