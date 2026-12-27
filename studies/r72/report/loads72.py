# SPDX-License-Identifier: MIT
"""Door course: kinematic envelope, wrist leverage, torque and mass comparison."""
import csv,sys,math
from pathlib import Path
def read(n):
    with (Path(sys.argv[1])/(n+'.csv')).open()as a:return list(csv.DictReader(a))
a=read('attested')
b=read('native_hits')
hit={x['id']for x in b if float(x['common_mm3'])>0}
assert hit=={x['id']for x in a if int(x['witnesses'])}
clear=[t for t in a if t['id'] not in hit]
print('External collision witnesses',len(hit),'of',len(a),'sampled approaches.')
assert {(float(t['W']),int(t['side']),float(t['reach'])) for t in clear}=={(914.4,1,535)}
c=read('cuff')
print('Self-interference',sum(float(x['mm3'])>0 for x in c),'of',len(c),'fold poses. Maximum %.3f cubic mm.'%max(float(x['mm3']) for x in c))
q=read('course')[0]
angle=math.radians(float(q['deg'])-float(q['H']))
tip_force=22.2*.69/.40
trans=tip_force*math.sin(angle)
work=22.2*.010+22.2*.69*.9336*math.radians(110)
for s in read('moments'):
    wrist=float(s['wrist_to_axis'])
    tor=wrist*trans/1000
    assert abs(float(s['W_cross_Nm'])-tor)<1.e-6
    assert abs(float(s['face_J'])-work)<1.e-6
    print('Axis at %.0f mm, %.3f Nm transverse, %.3f Nm factored.'%(wrist,tor,1.5*tor))
print('5 Nm alone allows %.3f mm, or %.3f mm with 1.5 factor. Additional tip mass ignored.'%(5000/trans,5000/trans/1.5))
print('End of swing %.3f N with moment arm %.3f m, yaw moment %.3f Nm.'%(tip_force,.9336*.4,tip_force*(.263*math.cos(angle)+.546*math.sin(angle))))
for q in read('work'):
    work_roll=float(q['mass'])*9.80665*float(q['cr'])*float(q['assumed_m'])
    E=(51*float(q['seconds'])+(work_roll+work)/.60)/3600
    assert abs(E-float(q['electrical_example_Wh']))<1e-6
    if q['rollback']=='90'and float(q['cr'])==.015 and float(q['mass'])<130:
        print('Optimistic contact plus rolling equivalent %.4f Wh. Separate 51 W for this duration %.4f Wh. No mission addition.'%((work_roll+work)/2160,51*float(q['seconds'])/3600))
print('Swing motion, opening alone and safe passage are separate tests.')

