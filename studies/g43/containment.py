# SPDX-License-Identifier: MIT
"""S43 coupon-only lateral escape bound, internal length stop and adverse screw clearance."""
from common import *
from itertools import combinations,product
def bound(out):
    records=[]
    # For each installation take the remaining two anchors after any single loss.
    for name,ax in [('A or seat',[24,115,205]),('B',[58,125,203])]:
        for i,j in combinations(ax,2):
            for bias,tilt in product([.2,.38],[0,.5,1]):
                r=(9.5-7.951)/2+bias+20.2*math.tan(math.radians(tilt))
                # Linear interpolation of displacement on the rigid centerline, then bound 10.1 transverse width.
                end=max(abs((j-x)/(j-i))+abs((x-i)/(j-i)) for x in [0,230.38])
                angular=2*r/(j-i)
                motion=r*end+10.1*angular
                records.append(dict(rail=name,pair=f'{i} to {j}',bias=bias,tilt=tilt,station_limit=r,end_multiplier=end,angular_deg=math.degrees(2*math.asin(angular/2)),max_planar_travel=motion,reserve_vs_old_15=15-motion,minimum_new_edge_allowing_cut=27.4-.38-motion))
    write(out,'escape',records)
    print('plan bound',max(r['max_planar_travel']for r in records))
    # Equal and opposite case signs are irrelevant to the magnitude screen.
    records=[]
    for clearance,loosen,actual_open in product([.75,1,1.35],[0,.5,1,2,4],[6,6.5,7.951,8]):
        records.append(dict(initial=clearance,turns=loosen,slot=actual_open,axial_free=clearance+loosen,remaining_gross_mm=11.25-loosen,shaft_minus_slot_mm=7.951-actual_open))
    write(out,'loosening',records)
if __name__=='__main__':bound(sys.argv[1])

