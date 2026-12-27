# SPDX-License-Identifier: MIT
"""Test EE71/G70 sensitivity only. No energy sink, current or stopping guarantee."""
import csv, math, sys
from pathlib import Path
def rows(tag):
    with (Path(sys.argv[1])/(tag+'.csv')).open(encoding='utf-8-sig')as f:
        return list(csv.DictReader(f))
def ck(x,y):
    assert abs(x-float(y))<1e-5
print('12 A peak drive using 2.36 Nm/A RMS. Ideal torque %.4f Nm'% (12*2.36/math.sqrt(2)))
for r in rows('phase_limits'):
    T,v,temp,eta,logic=[float(r[k]) for k in ['T','v','hot','eta','logic']]
    phase=T*math.sqrt(2)/2.36
    motor=T*v/75+.75*.39*phase**2*temp
    up=36.792+(4.176+logic+68+39*(r['mode']=='stock'))/eta
    W=1.05*(4*motor+up)
    ck(W,r['W5'])
    ck(12-phase,r['peak12'])
    if r['mode']=='T51' and (T,v,logic,temp,eta)==(20,60,24,1,.89):
        caps=[W+float(r['margin'+suffix]) for suffix in ['2','30','180']]
        print('Nominal study, 20 Nm each at 60 mm/s. Peak spare %.4f A. Screened %.2f W, cold caps %.2f / %.2f / %.2f W'%(12-phase,W,*caps))
        print('Cold 30 s equivalent equal torque %.3f Nm at same assumptions.'%((math.sqrt(.8**2+4*(1.5*.39/2.36**2)*(caps[1]/1.05-up)/4)-.8)/(2*1.5*.39/2.36**2)))
fail=0
for r in rows('regen'):
    m,v,h,s,u,initial=map(float,[r[i]for i in ('m','v','descent','roll','uF','initial')])
    en=m*(.5*v*v+9.81*(h+.02*s))
    V=math.hypot(initial,math.sqrt(2e6*en/u))
    ck(V,r['unclampedV'])
    if V>60:fail+=1
print('Above 60 V in ideal bus-only sensitivity %d/%d, excluding rotational energy and real dissipation.'%(fail,len(rows('regen'))))
p=rows('stagger_checks')
x={r['test']:int(r['hits'])for r in p if r['dx']=='26'}
assert x['clampTools0_90']==2 and sum(x.values())==2
print('Staggered clamp. Two G66B long-tool obstructions. G70 subset does not certify full access.')
