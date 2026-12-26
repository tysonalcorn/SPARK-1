# SPDX-License-Identifier: MIT
"""Rigid radial engagement for the 2.5 mm cylindrical pilot followed by its 0.50 mm lead-in."""
from pathlib import Path
import math,csv,sys
p=Path(sys.argv[1])if len(sys.argv)>1 else Path('.')
with (p/'reserve.csv').open('w',newline='')as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('lift_mm roll_deg bore_shift_mm round_shift_mm overlap_mm slot_normal_shift_mm round_interferes slot_interferes release'.split())
 for lift in (0,2,2.5,2.6,2.75,2.9,2.95,2.96,3):
  for angle in (-2.2,-.5,.5,2.2):
   a=math.radians(angle)
   # Fixed M3 centre only. Loss of the M3 or translational clearance requires separate containment.
   hole=abs(16*math.sin(a/2))
   rd=abs(30*math.sin(a/2))
   normal=abs(7*math.sin(a))
   assert 7*(1-math.cos(a))<.5
   clearance=.12+max(0,lift-2.5)
   w.writerow([lift,angle,round(hole,7),round(rd,7),round(3-lift,7),round(normal,7),int(lift<3 and rd>clearance),int(lift<3 and normal>clearance),0])
