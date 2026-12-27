# SPDX-License-Identifier: MIT
"""Post-release pressure bar, independent contact model. Project onto moving normal.
The oblique example uses a 60 mm/s rollback cap from the fully open pose.
"""
from math import sin,cos,radians,sqrt
from pathlib import Path
import sys,csv
def read(name):
    with (Path(sys.argv[1])/(name+'.csv')).open() as f:return list(csv.DictReader(f))
q=read('course')[0]
assert q['stage']=='release'
phi=radians(float(q['deg'])-float(q['H']))
along=.4*(914.4+19.2)
def gap(t,acc,tau,lag,rate):
    delta=radians(rate*t)
    needed=105*(1-cos(delta))+along*sin(delta)+10*min(1,t/tau)
    dt=max(0,t-lag)
    if acc=='instant_60':back=60*dt
    elif float(acc)==0:back=0.
    else:
        a=float(acc)
        back=a*dt**2/2 if a*dt<=60 else 60*dt-1800/a
    return back*cos(phi-delta)-needed
N=0;fail=0;finite=0
for r in read('separation'):
    rate={'slow60':.25,'std110':15.6}[r['law']]
    tau,lag=map(float,(r['bar_s'],r['lag_s']))
    acc=r['accel_mm_s2']
    g=min(gap(i/1000,acc,tau,lag,rate)for i in range(1001))
    assert abs(g-float(r['minimum_mm']))<1e-6
    hit=g<-1e-6
    assert hit==bool(int(r['intrusion']))
    N+=1;fail+=hit
    if acc!='instant_60' and float(acc)>0:
        assert hit
        finite+=1
assert N==100 and fail==98 and finite==60
print('Forced contact %d/%d including %d finite acceleration trials.'%(fail,N,finite))
for rate in [.25,15.6]:
    # Slowest bar return in the model has the smallest normal velocity.
    approach=along*radians(rate)+10/1.
    speed=approach/cos(phi)
    print('%.2f deg/s and a 1 s bar return require %.3f mm/s initial axial speed.'%(rate,speed))
    if rate==15.6:assert speed>60
    # At rest the velocity term is zero. Any finite acceleration starts with interference.
    for tau in (.02,.5,1):
        def stroke(t):
            return max(0,-gap(t,'300',tau,0,rate)/cos(phi-radians(rate*t)))
        best=max(stroke(i*.001) for i in range(1001))
        row=next(r for r in read('retract')if float(r['bar_s'])==tau and r['law']==('slow60' if rate==.25 else 'std110'))
        assert abs(float(row['extra_stroke_tool_axis_mm'])-best)<1e-6
        print('  Bar %.2f s requires at least %.3f mm extra travel in first second at 300 mm/s2.'%(tau,best))
print('Contact implication only. No force, force limit or actuator command derived.')

