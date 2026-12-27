# SPDX-License-Identifier: MIT
"""Project the entire parked straight sweep, not just a grid of positions."""
import csv,sys
from pathlib import Path
from math import sin,cos,radians,dist
def rows(k):
    with (Path(sys.argv[1])/(k+'.csv')).open() as f:return list(csv.DictReader(f))
body=rows('Pindex')
def span(z0,z1):
    # In body coordinates the path direction is X. Only Y matters for
    # an infinite straight sweep. Use each rigid body's interval at the test heights.
    members=[r for r in body if float(r['Z'])>z0 and float(r['z'])<z1]
    return min(float(r['y']) for r in members),max(float(r['Y']) for r in members)
whole=span(0,2050)
hand=span(900,960)
print('AABB lateral envelopes at full / handle heights, mm',whole,hand)
def window(s,d,angle,yaw):
    h=radians(yaw)
    a=radians(s*d*angle)
    # Centreline intersection y at x=0 has transverse coordinate y*cos(h).
    # Keep jamb clearance positive in the passage component between the jambs.
    jamb=428.4*cos(h)-95*abs(sin(h))
    lo,hi=-jamb-whole[0],jamb-whole[1]
    for x,y,dx,dy,w in [(0,427,22,427,whole),(-56,760,34,62,hand)]:
        centre=s*428.4*cos(h)+x*sin(a-h)-s*y*cos(a-h)
        half=dx*abs(sin(a-h))+dy*abs(cos(a-h))
        if s==1:hi=min(hi,centre-half-w[1])
        else:lo=max(lo,centre+half-w[0])
    return lo/cos(h),hi/cos(h)
matches=0;total=0;false_clear=0
for r in rows('passage'):
    lo,hi=window(*[float(r[k]) for k in ('hinge','direction','held_deg','yaw_deg')])
    ok=lo<float(r['y_at_plane'])<hi
    matches+=ok==bool(int(r['clear']))
    total+=ok
    false_clear+=not ok and int(r['clear'])
print('48 sampled routes. Continuous positives, status agreements, sampled clear outside window',total,matches,false_clear)
for ext in (0,2,5):
    for d in (1,-1):
        ch=[window(s,d,a,h) for h in (-ext,0,ext) for s in (-1,1) for a in (88,90)]
        lo,hi=max(t[0] for t in ch),min(t[1] for t in ch)
        print('direction',d,'sampled yaw ±',ext,'common interval, mm',round(lo,3),round(hi,3),'nonempty',lo<hi)
traces=rows('swing')
good=[]
for r in rows('swing_summary'):
    a=[s for s in traces if all(s[k]==r[k] for k in ('hinge','direction','reach'))]
    assert len(a)==91
    count=0
    for x in a:
        # independent handle path from 800 mm hinge offset and 90 mm protrusion
        sign=int(x['hinge'])
        t=radians(sign*int(x['direction'])*int(x['deg']))
        ref=(-90*cos(t)+sign*800*sin(t),sign*(428.4-800*cos(t))-90*sin(t))
        b=radians(float(x['yaw_deg']))
        wrist=(float(x['x'])+float(x['reach'])*cos(b)+263*sin(b),float(x['y'])+float(x['reach'])*sin(b)-263*cos(b))
        assert dist(ref,wrist)<1e-6
        count+=int(int(x['leaf_hits'])+int(x['jamb_hits'])>0)
    assert count==int(r['hit_poses'])
    if not count:good.append([float(a[-1][k]) for k in ('direction','x','y','yaw_deg')])
assert len(good)==4 and all(i[0]==-1 for i in good)
print('Four core-clear pull paths. Residual distance to plane, absolute yaw, absolute Y offset (mm, degrees, mm)')
for d,x,y,h in good: print(round(-x,2),round(abs(h),2),round(abs(y),2))
print('No continuous transition between grip/release and parked transit demonstrated.')

