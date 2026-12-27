# SPDX-License-Identifier: MIT
"""Reconcile the same four coil loads on unlike energy baselines. No integrated motor data."""
from pathlib import Path
import csv,sys,math
G,Q=map(Path,sys.argv[1:])
def rows(p,n):
    with (p/(n+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def ck(x,y):
    assert abs(x-float(y))<1e-5,(x,y)
raw=next(float(t['kg'])for t in rows(G,'mass')if (t['pose'],t['mode'],t['provision_each'])==('park','growth','0.45'))
t51=next(t for t in rows(Q,'energy')if (t['model'],t['route'],t['env'])==('T51','mixed3','mild'))
dx=next(float(t['extra_kg'])for t in rows(Q,'stagger_moment')if t['dx']=='26')
m=raw+float(t51['kg'])-129.74526796+dx
ck(m,max(float(q['m'])for q in rows(Q,'regen')))
print('Separate geometry mass proxy %.6f kg. No door or head substitution and no motor energy substitution.'%m)
for opt in ('stock','park','T51','T51idle'):
    subset=[t for t in rows(Q,'brake') if (t['trip'],t['condition'],t['option'])==('mixed3','mild',opt)]
    base=next(float(t['drive_Wh'])for t in subset if float(t['per_wheel'])==20)
    for t in subset:
        draw=base+(4*float(t['per_wheel'])-80)*1.85/.89
        margin=float(t51['DCap'])-1.05*draw
        ck(draw,t['drive_Wh']);ck(margin,t['drive_margin'])
        if float(t['per_wheel'])==17:
            print('%s 17 W per wheel, unchanged motor model. D %.3f Wh, margin %+.3f Wh'%(opt,draw,margin))
            if opt=='T51':
                print('Corresponding additional average rolling power per wheel before losing margin %.3f W'%(margin/(4*1.85*1.05)))
j=raw*(.06**2/2+9.81*.00635)
print('G70 60 mm/s, 6.35 mm descent. Ideal translation plus elevation %.3f J. Bus-only 4700 uF sensitivity %.2f V'%(j,math.sqrt(54.6**2+2*j/.0047)))
a=[r for r in rows(G,'approach')if r['stage']=='exposed']
assert len(a)==164 and all(int(r['blocked'])==0 for r in a)
print('164 exposed chassis path records clear. Internal key obstruction checked separately.')
