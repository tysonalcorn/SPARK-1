# SPDX-License-Identifier: MIT
"""Receiver profile check. G75 reference and G76 alternative are mutually exclusive."""
import csv, math, sys
from pathlib import Path
import cadquery as cq

out,station=map(Path,sys.argv[1:])
def read(p):
    a=list(csv.DictReader(p.open()))
    assert a and all(r['release']=='0' for r in a)
    return a
pieces=read(station/'module_map.csv')
assert len(pieces)==len({r['id'] for r in pieces})==374
angles={r['id'].split('_')[0] for r in pieces if r['item']=='1006'}
assert len(angles)==4
# Circular fillet, above its tangent to the inner wall. At the housing top
# a width 60 mm strip interrupts just the first 0.875 mm of rise.
r=9.525
z=105-(120-6.35-r)
v=60*(r*z-.5*(z*math.sqrt(r*r-z*z)+r*r*math.asin(z/r)))
contacts=read(out/'angle_contacts.csv')
assert len(contacts)==168
for row in contacts:
    is_hit=row['version']=='uncut_lip' and row['other'].endswith('_housing')
    assert abs((v if is_hit else 0)-float(row['overlap_mm3']))<.000001
    assert int(is_hit)==int(row['hit'])
assert {r['station'] for r in contacts if r['hit']=='1'}==angles
print(f'Uncut lip in housing {v:.6f} mm3 at each of 4 stations. Local sharp crown approximation.')
depths=[]
for row in read(out/'cutter.csv'):
    radius,wall=map(float,(row['radius'],row['wall']))
    rise=max(0,107-120+wall+radius)
    depth=wall+rise**2/(radius+math.sqrt(radius**2-rise**2))
    depths.append(depth)
    assert abs(depth-float(row['max_window_depth']))<1e-6
assert len(depths)==24
print(f'Maximum stock interruption {max(depths):.5f} mm. Reach-only spare after 1 mm allowance {9.525-max(depths)-1:.5f} mm.')
# R75 published installed.csv, four *_joined bodies of the same volume.
old=74609.43979964
shapes=cq.importers.importStep(str(out/'window.step')).solids().vals()
assert len(shapes)==4 and all(s.isValid() and abs(s.Volume()-75736.675295)<.005 for s in shapes)
gain=sum(s.Volume()-old for s in shapes)*.00270
print(f'Substitution only. Four finished windows would add {gain:.3f} g at 2.70 g/cm3. No change to reference mass or count.')
print('Fit alone cannot clear fatigue, stock size, tilt, binding, or joint retention.')
