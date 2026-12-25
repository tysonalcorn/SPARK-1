"""Read-only checks on the frozen SPARK-1 research files. Not machine control.
Run with Python 3.11+, assertions on and CadQuery 2.7.0.
"""
import csv
from hashlib import sha256
from io import BytesIO
from math import asin, degrees, hypot, sqrt
from pathlib import Path
from zipfile import ZipFile
import cadquery as cq

root = Path(__file__).resolve().parents[2]
def table(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))

def shapes(path, data, names):
    with ZipFile(path) as z:
        ids = z.read(names).decode().splitlines() if isinstance(names, str) else names
        ss = cq.Shape.importBrep(BytesIO(z.read(data))).Solids()
        assert len(set(ids)) == len(ids)
        return dict(zip(ids, ss, strict=True))

def overlap(a, b):
    return sum(abs(s.Volume()) for s in a.intersect(b).Solids())

if not __debug__:
    raise RuntimeError('Assertions required')
for line in (root / 'SHA256SUMS').read_text().splitlines():
    h, rel = line.split('  ',1)
    assert sha256((root / rel).read_bytes()).hexdigest() == h, rel
S = root / 'studies/s36/results'
L = root / 'hardware/head/h48/l13/results'
G = root / 'studies/g37/results'
ids = [r['id'] for r in table(S / 'installed.csv')]
fixed = shapes(S/'Fixed.zip', 'assembly.brep', ids)
assert len(fixed) == 2233
sockets = shapes(S/'contact.zip', 'contact.brep', [r['id'] for r in table(S/'fixtures.csv')])
for x in (-1, 1):
    for y in (-1, 1):
        u, v = 30*x, 94.5*y
        bit = cq.Solid.makeCylinder(7.5,224.4,(u,v,0)).cut(cq.Solid.makeCylinder(3.5,19,(u,v,212)))
        hook = sockets[f'hook{x}_{y}']
        clash = overlap(bit,hook)
        assert abs(clash-906.22182) < .001
        print('S36 under-nut path vs hook',x,y,round(clash,4),'mm^3')
assert 2*hypot(3,4.5) < 20/sqrt(3)
# The rail top is 256. Keep this datum with the same total growth as the ±2 gauge.
grin = cq.Solid.makeBox(369,104,128,(-114,-52,256))
v = overlap(fixed['S36_apron'],grin)
assert abs(v - 8652.8) < .01
print('EE36 expanded pack seated on reserved rail vs apron',round(v,3),'mm^3')

def source(w):
    return 42 * (42-sqrt(42**2-4*.35*w)) / .7

for profile in ['target', 'slow restart']:
    phases = [p for p in table(S/'mission.csv') if p['profile']==profile and p['delayed']=='1']
    def wh(extra):
        total = 0.
        for p in phases:
            sensor = .538562 if p['load'] in {'roll','turn','lip','arm','wait','camera'} else 0
            total += source(float(p['regulated_W']) + sensor + extra)*float(p['seconds'])/3600
        return total
    assert abs(wh(0)-{'target':1080.99335,'slow restart':1228.63704}[profile]) < .0001
    print(profile,'delayed dispatch residual Wh',round(1152-wh(0),3),'and with 10 W extra terminal demand',round(1152-wh(10),3))

ids2 = [r['id'] for r in table(G/'portsX2.csv') if r['view']=='docked']
X = shapes(G/'portsX2.zip','docked.brep',ids2)
assert len(X) == 67
for k in ('L','R'):
    plate = X[f'plate_{k}_outer'].translate((.21,0,0))
    seal = X[f'seal_{k}_outer']
    screws = [p for name,p in X.items() if name.startswith('capScrew_'+k)]
    assert len(screws)==4 and sum(overlap(plate,q) for q in screws)<1e-6
    print('G37 split retainer at 0.21 mm, screw clearance retained, sleeve overlap',k,round(overlap(plate,seal),5))
    assert overlap(plate,seal)>.04
new = shapes(L/'core.zip','parts.brep','parts.txt')
removed = {r['id'] for r in table(L/'old.csv') if r['action']=='remove'}
gone = removed | {k for k in fixed if k.startswith('U24_neck')}
assert len(gone)==158 and gone <= fixed.keys() and len(new)==74
assert len((fixed.keys()-gone) | new.keys())==2149
t = new['U13_turn']
w = new['U13_case_washer_3']
bolt = new['U13_case_3']
def rotate(theta):
    return t.rotate((0,0,0),(0,0,1),theta)
start = 45 - degrees(asin(9/(35*sqrt(2))))
assert rotate(34.52).distance(w)>.003 and overlap(rotate(34.53),w)>.0008
hits = overlap(rotate(45),w) + overlap(rotate(45),bolt)
assert abs(hits-109.13428)<.001
print('L13 modeled trigger contact begins near',round(start,5),'deg, combined overlap at 45 deg',round(hits,4),'mm^3')
clash = overlap(new['U13_skin_0'].translate((-85,0,0)),fixed['T8_U2_rear_R'])
assert abs(clash-323.72324)<.01
print('L13 lateral withdrawal overlap',round(clash,4),'mm^3')
mass = sum(float(r['mass_g']) for r in table(L/'groups.csv') if r['group'] in {'upper','pitch','carrier','link','rotating'})
print('L13 rotating grams',round(mass,4),'4.5 g axial load N',round(mass*.0045*9.80665,4))
assert abs(mass-2754.592)<.001
print('Expected failures reproduced. No physical qualification.')
