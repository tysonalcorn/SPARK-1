# SPDX-License-Identifier: MIT
"""G69 torque and budget cross-check. Inputs G69 results and EE70 tables."""
import csv,sys,math
from pathlib import Path
def table(i,n):
    with (Path(sys.argv[i])/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def eq(a,b):assert abs(a-float(b))<1e-5,(a,b)
for n in ['parallel','hollow']:
    q=[r for r in table(1,'collision_map') if r['case']==n]
    assert len(q)==4
    print(n,'reported fixed and internal hits',sum(int(r['vs_178']) for r in q),sum(int(r['in_model']) for r in q))
assert len(table(1,'chain'))==16 and not any(int(r['hit_count'])==0 for r in table(1,'chain'))
for r in table(1,'speed'):
    t=float(r['delay_ms'])/1000
    acc=-9.80665*float(r['grade'])/math.hypot(1,float(r['grade'])) if r['model']=='coast' else 0
    v=float(r['v'])
    lead=1000*(v*t+acc*t*t/2)
    distance=lead+1000*(v+acc*t)**2/(.04*9.80665)
    eq(distance,r['total_mm'])
    if acc>0 and t==.1: print('v %.3f m/s, delay + decel %.3f mm, axle+gap travel %.2f s'%(v,distance,.40575/v))
radius=.009525/(2*math.sin(math.pi/30))
print('30T pitch radius %.4f mm, ideal 500 N ceiling %.3f Nm, 30.12 Nm design pull %.2f N'%(radius*1000,.9*radius*500,30.12/(radius*.9)))
# Manufacturer, BLV-R table p18. The archived 100:1 comparator used 50:1 numbers.
for rpm,prior,correct,limit in [(3000,13.7,27.4,500),(4000,10.3,20.6,450)]:
    cases=[r for r in table(1,'motor') if float(r['point'])==rpm]
    assert cases and all(float(r['motor_limit_Nm'])==prior for r in cases)
    assert min(correct*1.8,limit*.9*.04556)==min(prior*1.8,limit*.9*.04556)
    print('GFV5G100 at %d rpm corrected %.1f Nm, theoretical at wheel %.2f, overhang ceiling %.3f Nm'%(rpm,correct,correct*1.8,limit*.9*.04556))
print('BLVD-KRD: 4 x 5 A supply capacity at 48 V = 960 W, versus 499.2 W rated-input comparison. 55 - 54.6 = 0.4 V.')
for r in table(1,'motor'):
    v=float(r['v'])
    rpm=v*60*200/(2*math.pi*.075)
    eq(rpm,r['rpm'])
    eq(float(r['T'])/(.04556*.9),r['design_tight_N'])
    eq((500 if rpm<=3000 else 450)*.9*.04556,r['no_slack_ceiling'])
for r in table(1,'hollow_load'):
    eq(float(r['F0'])*50/(50+float(r['outset'])),r['cantilever_N'])
for a in [0,8]:
    for task,missing,limit in [('travel','0',.04556*.9*500),('hold','1',12)]:
        r,=[r for r in table(1,'duty') if r['angle']==str(a) and r['variant']=='narrow' and r['grip']=='good' and r['h']=='6.35' and r['op']==task and r['absent']==missing]
        print('6.35 mm at %+d deg, %s peak %.2f against screen %.2f Nm'%(a,task,float(r['peak']),limit))
m,=[r for r in table(2,'capacity') if r['case']=='prior' and r['trip']=='mixed3' and r['climate']=='mild']
a,=[r for r in table(1,'energy') if r['trip']=='mixed3' and r['env']=='mild' and r['nominal']=='1']
eq(4*19.4*111/60,a['coil_Wh_only'])
eq(4*(19.4+20),a['changeover_pulse_W'])
cap=float(m['dispatch'])
base,=[float(r['D']) for r in table(1,'energy') if r['trip']=='mixed3' and r['env']=='mild' and r['each_release_W']=='0.0']
delta=(float(a['D'])-base)/(4*19.4)
eq(cap-1.05*float(a['D']),a['D5'])
linear=(cap/1.05-base)/(4*delta)
assert abs(linear-float(a['max_each']))<.003
print('Independent linear interpolation threshold %.5f W per coil, carried %.5f'%(linear,float(a['max_each'])))
print('Release duty 111 min, coil only 143.56 Wh, source increment %.2f Wh. Allowed %.2f W each, margin %.2f Wh'% (delta*4*19.4,float(a['max_each']),float(a['D5'])))

