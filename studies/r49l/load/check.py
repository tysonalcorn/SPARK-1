# SPDX-License-Identifier: MIT
"""R49L independent L24 mass, yaw and arrest screens. Pass frozen ZIP as argument.
No physical validation, dynamic brake credit, or operating recommendation.
"""
import csv, hashlib, io, math, sys, zipfile
from pathlib import Path
import cadquery as cq

base=Path(__file__).resolve().parents[1]/'inputs'
raw=(Path(sys.argv[1]) if len(sys.argv)>1 else base/'SPARK-1-L24-review.zip').read_bytes()
digest=hashlib.sha256(raw).hexdigest()
assert digest=='a73fca1ec8e82d836b8e1b8a1d322f4b5fe50d1e98f7102de4f124d52d7a08ce'
z=zipfile.ZipFile(io.BytesIO(raw))
def rows(name):
    return list(csv.DictReader(z.read(name+'.csv').decode().splitlines()))
print('L24 digital review',digest)
centers={i['id']:i for i in rows('centres')}
parts={i['id']:i for i in rows('mass') if i['scope'] not in ('bench','workholding')}
assert len(parts)==len(centers)==678 and parts.keys()==centers.keys()
assert all(float(t['grams'])==float(centers[k]['g']) for k,t in parts.items())
def mass(k): return float(parts[k]['grams'])/1000
def moment(keys,axis):return sum(mass(k)*float(centers[k][axis])/1000 for k in keys)
dry=sum(map(mass,parts))
prov=sum(float(t['mid_kg']) for t in rows('L23-allowance') if t['group']!='drive_protection')
print('Head kg, middle provision, combined excluding remote',round(dry,9),round(prov,6),round(dry+prov,9))
print('Dry centroid mm',*[round(1000*moment(parts,a)/dry,4) for a in 'xyz'])
rotor_delta=math.pi*(23.44**2-20**2)*1*.00785
cartridge=cq.Shape.importBrep(io.BytesIO(z.read('core24.brep'))).Solids()
core={r['id']:t for r,t in zip(rows('core24'),cartridge,strict=True)}
assert len(core)==24 and all(t.isValid() for t in core.values())
rotor=core['rotor']
hub=core['K24_SL09_hub']
band=rotor.intersect(cq.Solid.makeCylinder(23.44,1,(0,0,907))).cut(cq.Solid.makeCylinder(20,1,(0,0,907)))
assert abs(rotor_delta-band.Volume()*.00785)<1e-5
assert abs(rotor.Volume()*.00785-mass('rotor')*1000)<1e-5
assert abs(hub.Volume()*.00785-mass('K24_SL09_hub')*1000)<1e-5
print('Rotor g, shoulder band g already included, before band g, hub gauge g',
      *[round(v,6) for v in (mass('rotor')*1000,rotor_delta,mass('rotor')*1000-rotor_delta,hub.Volume()*.00785)])
print('Conditional kg if 530 g includes hub and no separate hub mass',round(dry+prov-mass('K24_SL09_hub'),6))
prev={r['id']:r['group'] for r in rows('L21-mass')}
spinning=[k for k in parts if parts[k]['scope']=='vehicle rotating' or
          prev.get(k) in ('upper','spinning crown') or k.startswith('split')]
gm=9.80665
moving=sum(map(mass,spinning))
first=math.hypot(moment(spinning,'x'),moment(spinning,'y'))
a=4.5*gm*math.sqrt(2)
print('Represented rotating kg, horizontal eccentricity mm, z mm',*[round(v,6) for v in
      (moving,first/moving*1000,moment(spinning,'z')/moving*1000)])
print('Shock 4.5 g per horizontal axis, worst heading. Nm without provisions, maximum eccentricity mm at 4 Nm',
      round(first*a,5),round(4000/(moving*a),4))
print('4 Nm static minimum / 1.65 Nm demand',round(4/1.65,4),'static only')
# Separate sensitivity charging all motor and bearing mass to rotation.
high=moving+.605+mass('TBM2G09413A')+mass('CRBS808VUU')
fr=high*a
fa=high*gm*5.5
e=.05*math.sqrt(2)
for h in [1.0865,1.13]:
    M=fr*(h-.9682)+fa*e
    p=fr+M/.044+.44*fa
    factor=15500/(3*p)
    ref=next(r for r in rows('bearing') if abs(float(r['kg'])-high)<1e-6 and float(r['z'])==h*1000)
    assert abs(float(ref['precision'])-factor)<1e-8
    print('z m, allocated kg, yaw Nm, overturning Nm, precision',h,round(high,6),round(fr*e,3),round(M,3),round(factor,4))
peak=2*fa*(1+1.65/.25)
print('Adverse linear 0.25 mm stop N, sector N including 82 mm moment couple',round(peak,2),round(peak+M/.082,2))
for kt,r in [(.269,.55*(1+.00393*60)),(.269*.90,.55*1.10*(1+.00393*130))]:
    i=1.65/kt
    loss=1.5*r*i*i
    print('Sensitivity A rms, Cu W, max K/W at 40 to 85 C incl 3.5 W release',
          round(i,4),round(loss,3),round(45/(loss+3.5),4))
print('Physical hold. Static minimum applies only after conditioning. Shock torque, catch and actual cooling unqualified.')
print('OEM references: Kendrion BA SL 500..A00 2023 tables 42/1, 43/1 and 43/2. Kollmorgen TBM2G guide Rev B pp. 40-41. URLs in frozen BRAKE.md.')
