# SPDX-License-Identifier: MIT
"""Inspection fixture socket sensitivity. Static geometric witnesses only."""
import csv,sys,math
from pathlib import Path
import cadquery as cq
s=Path(sys.argv[1])
def read(name):
    with (s/'out'/(name+'.csv')).open(newline='')as f:return list(csv.DictReader(f))
short,deep=read('short_socket'),read('deep_socket')
assert len(short)==664 and all(int(r['hits'])==0 for r in short)
assert [(r['X'],r['side'],r['retreat_mm']) for r in deep if int(r['hits'])]==[('277','-1','35'),('277','1','35')]
print('Host study records: 664 short-gauge poses clear. Both 65 mm gauges hit at 35 mm retreat at the tray.')
parts=cq.importers.importStep(str(s/'exchange/carrier.step')).val().Solids()
def socket(y,dx=0):
    tube=cq.Solid.makeCylinder(5.5,45,(178+dx,y,-66),(0,0,1))
    return tube.cut(cq.Solid.makeCylinder(4.2,15,(178+dx,y,-35),(0,0,1)))
def vol(a,b):
    return sum(x.Volume() for x in a.intersect(b).Solids())
for i,y in [(15,-6),(20,6)]:
    own=parts[i:i+5]
    width=own[-1].BoundingBox().xlen
    clearance=4.2-width/2
    assert abs(clearance-(4.2-7/math.sqrt(3)))<1e-6
    fixed=socket(y)
    assert max(vol(fixed,p)for p in parts)<1e-6
    # A rigid shift of the whole pin group stays within both tee bores.
    q=[p.translate((.28,0,0))for p in own]
    others=parts[:i]+parts[i+5:]
    assert min(q[0].distance(p)for p in others)>.01999
    assert max(vol(t,p) for t in q for p in (parts[13],parts[-1]))<1e-6
    crash=vol(fixed,q[-1])
    assert crash>0.01
    recentered=socket(y,.28)
    assert max(vol(recentered,p)for p in others+q)<1e-6
    print(f"Y={y:+} AF7 nut. Centered OD11 ID8.4 gauge radial gap {clearance:.4f} mm; 0.28 mm pin offset, {crash:.4f} mm3 interference on nominal axis.")
print('Tracking each actual pin center clears the local seated gauge. A round cavity tests clearance only, not torque transfer or access for a real handle.')
