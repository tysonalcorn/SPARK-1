# SPDX-License-Identifier: MIT
"""Supply sag with a constant-power load. Durations are study pulses, not validated ratings."""
import sys,csv,math
from pathlib import Path
def read(name):
    with (Path(sys.argv[1])/(name+'.csv')).open()as f:return list(csv.DictReader(f))
passed=failed=0;matched={}
for q in read('voltage'):
    W,O,R=map(float,(q['W'],q['openV'],q['R']))
    if O**2<4*R*W:
        assert not q['A']
        failed+=1;continue
    V=O/2+math.sqrt((O/2)**2-W*R)
    I=W/V
    assert abs(float(q['V'])-V)<1.e-5 and abs(float(q['A'])-I)<1.e-5
    ceiling=min((O-41.5)/R,19)
    limit=ceiling*(O-ceiling*R)
    assert abs(limit-W-float(q['margin']))<.002,(q,limit)
    good=I<=19 and V>=41.5
    passed+=good;failed+=not good
    if q['T']=='0' and q['rail']=='D' and q['path']=='paired' and q['s']=='2':
        matched[q['id']]=(V,I,W,limit)
print('Voltage / current arithmetic. Within both limits %d of %d grouped comparisons.'%(passed,passed+failed))
matrix={r['id']:r for r in read('matrix')}
for k in ('B44','A24park','T51'):
    V,I,W,P=matched[k]
    minW=W-1.05*4*float(matrix[k]['coil'])/float(matrix[k]['D_eta'])
    b=next(v for v in read('cold_boundary') if v['path']=='paired' and v['s']=='2' and v['id']==k)
    assert abs(minW-float(b['idealCoilsOffW']))<1.e-5 and minW>P
    print('%s cold pair %.3f V %.2f A. Even zero coil load still %.2f W above limit.'%(k,V,I,minW-P))
q=[r for r in read('duty') if r['route']=='survey' and r['id']=='B44' and r['stage'] in ('door sill','car sill')]
times=[float(v['s'])/n for v,n in zip(q,[24,2])]
assert times==[5,6]
print('If split equally, %.0f s/door and %.0f s/elevator transition vs 2 s source screen. Pulse profile still required.'%tuple(times))

