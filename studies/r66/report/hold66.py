# SPDX-License-Identifier: MIT
"""Quasi-static handover. One side on the lip, same-side flat contact cannot deliver motor torque.
Set a separate ideal 5 Nm retainer at the flat only as a sensitivity. No stopping delay credited."""
import math,csv,sys
from pathlib import Path
with open(Path(sys.argv[1])/'mass.csv')as f:
 r=next(r for r in csv.DictReader(f) if r['pose']=='park'and r['mode']=='travel')
print('Reference S61-C folded kg',round(float(r['kg']),4))
for h in (6.35,12.7):
 # Corner coordinates (0,0) and (g,h). Lower-support intersection for small h.
 R=75.;g=31.75
 phi=math.acos(1-h/R)
 if R*math.sin(phi)<g:phi=math.atan2(h,g)+math.asin(math.hypot(g,h)/(2*R))
 k=math.tan(phi)
 for d in (0,.02):
  W=float(r['kg'])*9.80665/math.hypot(1,d)
  right=W*(1-float(r['Y'])/217.5)/2
  required=(k+d)/(1-d*k)
  print('rise/grade, zero flat restraint grip demand SF=1,1.5',h,d,round(required,4),round(1.5*required,4))
  for mu in (.5,.65):
   assert required*1.5>mu
   # Max edge longitudinal force is -p times vertical, positive p implies reversal.
   p=(k-mu/1.5)/(1+k*mu/1.5)
   assert p>0
   cap=(5/(1.5*.075)-d*right)/p
   # Load may be still more restricted by available flat grip, pitch or seating.
   torque=1.5*.075*(d*right+p*300)
   print('edge grip',mu,'right total N',round(right,2),'5 Nm max edge vertical N',round(min(cap,right),2),'Nm needed if 300 N on edge',round(torque,3))

