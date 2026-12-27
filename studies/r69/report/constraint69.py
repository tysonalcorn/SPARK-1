# SPDX-License-Identifier: MIT
"""Necessary geometry only for centered lever following with zero wrist plan rotation and lateral no-slip."""
import csv,math,sys
from pathlib import Path
def read(f):
    with (Path(sys.argv[1])/(f+'.csv')).open() as g:return list(csv.DictReader(g))
def radius(z,e):
    v=315**2+305**2+2*315*305*math.cos(math.radians(e))-(z-930)**2
    return 161.4+math.sqrt(max(0,v))
def interval(z):
    return (radius(z,128.77213),radius(z,121.22787))
def bound(d,r,start,a,b):
    # u is relative yaw in deg. The derivative's numerator is monotonic on this interval.
    # Pick the slower end of each 0.005 degree cell, with cooperative arbitrary extension.
    def n(j):
        t=math.radians(j/200)
        return 90*math.cos(t)-d*r*math.sin(t)
    dt=0
    for j in range(round(start*200),6000):
        k=min(n(j),n(j+1))
        v=1+k/((a if k<0 else b)+11)
        assert v>0
        dt+=.005/v
    return 15+dt
A=[];B=[]
for r in read('reach'):
    if r['tip']!='174':continue
    lo,hi=interval(float(r['actual_z']))
    assert abs(lo-float(r['extension_min']))<1e-6 and abs(hi-float(r['extension_max']))<1e-6
    if float(r['height'])<1200:A.append(lo);B.append(hi)
    else:assert hi<390
print(f'Centered reach common to the first three lever heights and depressed endpoints {max(A):.3f} to {min(B):.3f} mm. No X >=390 at 1219.2 mm.')
records=read('constraint')
assert len(records)==32 and min(float(r['palm_overlap_at30'])for r in records)>2.48
for d in (1,-1):
    for w in (812.8,914.4):
        r=w+19.2-65-80
        for line in records:
            if int(line['direction'])!=d or float(line['width'])!=w:continue
            u=float(line['starting_skew_at15'])
            got=bound(d,r,u,390,781.4)
            assert 0<float(line['upper_angle_for30'])-got<.04
        angles=[bound(d,r,-15,*interval(h)) for h in [863.6,930.,1016.]]
        print(f'{w} mm direction {d:+d}, latest 30 deg skew at leaf angle <= {max(angles):.3f} deg after applying cuff screen for first three heights')
E=read('exit');O=read('opening')
assert len(E)==len(O)==160 and set(i['case']for i in E)==set(i['case']for i in O)
print('continuation',len(E),'positive exact closed overlaps',sum(float(e['overlap_mm3'] or '0')>0 for e in E),'upstream obstructed',sum(int(t['obstructed'])>0 for t in O))
assert all(t['latch']=='no latch evidence'for t in E)

