# SPDX-License-Identifier: MIT
"""EE70, separate pack and access challenge. Read-only review of modeled records."""
import csv,sys,collections,math
from pathlib import Path
def rows(n):return list(csv.DictReader((Path(sys.argv[1])/(n+'.csv')).open()))
tray=rows('fit')
def look(a,b,c,d):
    r,=[r for r in tray if r['option']==a and r['fixture']==b and r['test']==c and float(r['lateral'])==0 and float(r['dz'])==d]
    return int(r['hits']),float(r['mm3'])
assert look('N61','pan','motor',0)==(2,73500.)
assert look('N61','pan','lead',0)==(2,28000.)
for name in [('N61',0),('K165',7.5)]:
    print(name[0],'nominal wheel arch hits',look(name[0],'chassis','roof',name[1])[0])
# 135 mm motor in the width remaining after preserving the pan and tread.
for r in rows('length'):
    clear=float(r['outside'])-float(r['face'])-83-float(r['pan_clearance'])
    assert abs(clear-float(r['max_motor_mm']))<1e-6 and abs(clear-135-float(r['remaining_mm']))<1e-6
print('N61 Y241.5, wheel face 50, pan Y83. Room 133.5 mm vs 135.0 mm motor. Rear pan path overlap 73500 mm^3.')
print('EE70 single drive-stop loss, reference transition, nominal uniform friction:')
for v in ['B44','K165','N61']:
    a=[r for r in rows('equilibrium') if r['config']==v and r['surface']=='reference' and r['op']=='stop' and r['split']=='0.6']
    assert len(a)==48 and not any(int(r['both'])for r in a)
    print(v,len(a),'rejected records')
r,=[r for r in rows('partition') if r['model']=='prior' and r['type']=='any' and r['climate']=='mild' and r['n']==r['pairs']=='4']
assert r['rooms']=='7 6 6 5' and int(r['feasible_operationally'])==0
assert abs(469.37855867+42*3-float(r['minutes']))<1e-5
print('Prior 7+6+6+5 on four precharged pairs %.3f min. Attended continuations only.'%float(r['minutes']))
for case in ('prior','kinco46','nano','nanoAdverse'):
    u=rows('capacity')
    for trip in ['mixed3','mixed4','survey']:
        r,=[r for r in u if r['case']==case and r['climate']=='mild' and r['trip']==trip]
        d,t,cap=[float(r[j]) for j in ('D','U','dispatch')]
        assert abs(cap-1.05*max(d,t)-float(r['worst5']))<.00001
        print(case,trip,'%.2f D %.2f U, 5%% limiting reserve %.2f Wh'%(d,t,cap-1.05*max(d,t)))

