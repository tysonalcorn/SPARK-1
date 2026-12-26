# SPDX-License-Identifier: MIT
"""Check C47 counts, mass changes and sensitivity. No release."""
from pathlib import Path
import csv, hashlib, math
def rows(name):
 with open(name+'.csv')as f:return list(csv.DictReader(f))
def group(name,stage):return [r for r in rows(name)if r['stage']==stage]
for name,stage,n,blocked in [
 ('static','seated',26,0),('service','driver_early',16,0),('service','driver_late',16,16),
 ('service','axial_demate',2,0),('service','rear_access',2,0),('service','lid_remove',16,0),
 ('service','additions_tray_draw',2,0),('service','panel_prism',42,2),
 ('offsets','original',30,20),('offsets','offset',92,0),('offsets','stop_witness',12,12)]:
 a=group(name,stage)
 assert len(a)==n and sum(int(r['collisions'])>0 for r in a)==blocked,stage
assert sum(int(r['neighbours'])for r in rows('static'))==104
assert all(int(r['collisions'])==2 for r in group('offsets','stop_witness'))
assert len(rows('readback'))==52 and all(float(r['err_mm3'])<.001 for r in rows('readback'))
c=rows('continuity')
assert len(c)==74 and all(float(r['overlap_mm3'])<1e-4 for r in c)
for k,d in [('shield',3.2),('continuous',19.2),('loom',.9689997)]:
 assert abs(min(float(r['gap_mm'])for r in c if r['challenge'].startswith(k))-d)<1e-4
m=rows('mass');dg=sum(float(r['delta_g']) for r in m)
assert abs(dg-155.9571534)<1e-5
# Original S46-D totals including allowances from results/electrical-totals.csv
with open('sensitivity.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow('shoulder_mm S46D_kg C47_delta_g combined_kg x_mm y_mm z_mm release'.split())
 for case,kg,x,y,z in [(80,103.59348515971796,13.786320302070562,-19.933452925328158,352.45507016739487),(90,104.30457664971796,13.606996504768766,-21.515311455659678,356.393345248998)]:
  mass=kg+.001*dg
  cg=[(kg*u+.001*sum(float(r['delta_g'])*float(r[t+'_mm'])for r in m))/mass for u,t in zip([x,y,z],'xyz')]
  w.writerow([case,kg,dg,mass,*cg,0])
print('C47 verified, all release gates held.')
