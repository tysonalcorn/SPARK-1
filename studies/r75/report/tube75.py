# SPDX-License-Identifier: MIT
"""Station service fit sensitivities. These are tolerance screens, not machining instructions."""
from pathlib import Path
from math import pi,radians,tan
from collections import Counter,defaultdict
import csv,sys
def read(n):
    with (Path(sys.argv[1])/(n+'.csv')).open() as f:return list(csv.DictReader(f))
bores=read('rail_axes')
rails={x['id']:x for x in read('reference')if x['id'] in ('R1','R-1')}
assert len(bores)==50 and len(rails)==2
for name,x in rails.items():
    cuts=[a for a in bores if a['rail']==name]
    assert Counter(a['role'] for a in cuts)==dict(angle=12,keeper=4,frame=6,skin=3)
    bounds=list(map(float,x['bounds'].split()))
    L,W,H=[round(b-a,6)for a,b in zip(bounds[:3],bounds[3:])]
    t=3.175
    volume=L*(W*H-(W-2*t)*(H-2*t))-sum(2*t*pi*(float(a['diameter'])/2)**2 for a in cuts)
    assert abs(volume-float(x['volume']))<1e-5
    # Closest projected perpendicular sleeves. Body spans include the crossing.
    dx=[abs(float(a['x'])-float(b['x'])) for a in cuts if a['role']=='angle' for b in cuts if b['role']=='keeper']
    assert min(dx)==10.5 and dx.count(10.5)==2
    print(f'{name} two-wall net volume {volume:.4f} mm3. Two critical crossings, 0.50 mm sleeve gap, zero at opposed 0.25 mm errors.')
limits=read('sleeve_limits')
assert len(limits)==135
worst=defaultdict(float)
for a in limits:
    OD,ID,B,E,T,P=map(float,(a[k]for k in ('od','id','body','offset_each','tilt_deg','preload')))
    reserve=(.15 if OD==8 else .10) - 2*E - B*tan(radians(T))
    stress=P/(pi*(OD**2-ID**2)/4)
    assert abs(reserve-float(a['radial_left']))<1e-6
    assert abs(50.8-B-float(a['stock_sleeve_minus_body']))<1e-6
    assert abs(stress*1.25*1.5-float(a['required_yield_at125pct_sf15']))<1e-6
    worst[a['grade']]=max(worst[a['grade']],stress*1.25*1.5)
for k,v in sorted(worst.items()):print(f'{k}, largest required sleeve yield {v:.2f} MPa')
# Include the diagonal effect at the upper wall span. A one-axis pass does not imply XY clearance.
r=.10-51.689*tan(radians(.05))
print(f'Opposed 0.025 mm errors, 0.05 deg tilt and 51.689 mm span: one-axis margin {r-.05:.5f}, diagonal adverse {r-.05*2**.5:.5f} mm.')
assert r>.05 and r<.05*2**.5
reach=read('reach')
upper={x['key']for x in reach if x['operation']=='late_top_local_only' and float(x['overlap_mm3'])==0}
lower={x['key']for x in reach if x['operation']=='late_below' and float(x['overlap_mm3'])>0 and x['other']==x['station']+'_housing'}
assert len(upper)==24 and upper==lower
print('24 top openings have 24 corresponding underside obstructions after drive installation. No counterhold credit.')
