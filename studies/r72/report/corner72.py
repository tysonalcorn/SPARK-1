# SPDX-License-Identifier: MIT
"""Independent contact-loss bound. Differentiate loss of torque and loss of tire support."""
from pathlib import Path
import csv,sys,math
def read(name):
    with (Path(sys.argv[1])/(name+'.csv')).open() as f:return list(csv.DictReader(f))
axles={a['pose']:a for a in read('gross') if float(a['each'])==.45}
data=read('failure')
vals={}
for q in data:
    a=axles[q['pose']]
    x=float(a['x'])+int(q['dx'])+float(q['g'])*float(a['z'])
    y=float(a['y'])+int(q['dy'])
    front=(x+198)/374
    side=y/464
    mg=float(a['kg'])*9.80665
    i=['LF','RF','LB','RB'].index(q['lost'])
    pre=mg*[front/2+side,front/2-side,(1-front)/2,(1-front)/2][i]
    assert pre>0 and abs(pre-float(q['reaction_before']))<1e-5
    # Remove one corner from the rigid rectangle. Project the center on the opposite diagonal.
    u=(1 if i<2 else -1)*(x+11)/374
    v=(1 if i%2==0 else -1)*y/464
    margin=-(u+v)*374*464/math.hypot(374,464)
    assert abs(margin-float(q['triangle_mm_at_hard_stop']))<1.e-5
    vals.setdefault((q['pose'],q['lost']),[]).append(margin)
print('Missing contact with rear pivot loose leaves none of %d reaction sets balanced.'%len(data))
for label,l in sorted(vals.items()):
    print('%s %s after ideal stop, %d/%d outside, least %.3f mm.'%(*label,sum(v<=0 for v in l),len(l),min(l)))
assert sum(v<=0 for l in vals.values()for v in l)==48
for stage in ('bench','bare','assembled'):
    group=[r for r in read('access') if r['stage']==stage]
    print('Tool gauges obstructed %s %d/%d.'%(stage,sum(int(x['hits'])>0 for x in group),len(group)))
print('Removing output torque while retaining normal reaction is a different event.')
