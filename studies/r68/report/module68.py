# SPDX-License-Identifier: MIT
"""Independent G66 cartridge, fit and three-hour ledger replay."""
import csv
import sys
from pathlib import Path
from math import isclose
from collections import Counter
from itertools import product
g=Path(sys.argv[1])
def rows(k):
    with (g/(k+'.csv')).open(newline='') as f: return list(csv.DictReader(f))
def close(a,b):
    assert isclose(a,float(b),abs_tol=.00001),(a,b)
def one(k,**terms):
    x,=[r for r in rows(k) if all(r[t]==v for t,v in terms.items())]
    return x
# 5-axis interval grid. The battery pan consumes 83 + 2 mm in the service case.
fit=rows('replacement')
assert len(fit)==252 and all(float(r['mm3'])==0 and r['hit']=='0' for r in fit)
for stage in ['sweep0','sweep1','sweep2']:
    assert [one('optionAccess',stage=stage,station=n)['strikes'] for n in ['central','shoulder']]==['2','0']
def gaps(a,b,c,d,e):
    return (261.7+a-(259+b-c+e),86.2-c+e-85,259+b-c-d-197.8)
observed={}
for row in rows('tolerance'):
    x=tuple(float(row[k]) for k in ('plate','overall','tail','rim_width','install'))
    r,p,w=gaps(*x)
    for v,k in zip((r,p,w),('rim_clear','passing_clearance','width_to_rail')): close(v,row[k])
    observed[x]=(r,p,w)
ranges=(.2,1.2,1,.8,.35)
assert set(observed)==set(product(*[(-k,0,k) for k in ranges]))
ok=[sum(min(v)>n-1e-7 for v in observed.values()) for n in (1e-6,1)]
assert ok==[213,108]
r,p,w=map(min,zip(*observed.values()))
slack=min(v[0]+v[1] for v in observed.values())
print('B static pairs',len(fit),'grid all positive / >=1',ok,'of',len(observed))
print('Worst rim, service and rail (mm)',*[round(v,3) for v in (r,p,w)])
print('Best fixed outward shift, worst gap',round((r-p)/2,3),round((r+p)/2,3))
print('Worst sum rim+service',round(slack,3),'centered residual error limit for 1 mm both sides',round(slack/2-1,3))
assert (r+p)/2 < 0
# Reproduce installed geometry ledger using aluminium/steel densities and one
# whole-unit allowance per wheel. Existing fasteners are already in S60.
weights={}
for case,source in [('A','new'),('B','option')]:
    v={r['id']:float(r['mm3']) for r in rows(source)}
    s=[r for r in rows('signed') if r['case']==case]
    assert Counter(r['role'] for r in s)=={'add':78,'retire':34,'existing':64}
    delta=0
    for item in s:
        k=item['id']
        m=float(item['kg'])
        if item['role']=='add':
            t=2.70 if k in ('R1','R-1') or k.endswith(('roof','shield','angle')) else 7.85
            close(3.85 if k.endswith('housing') else 0 if k.endswith('wheel') else v.pop(k)*t*1e-6,m)
        if item['role']!='existing':delta+=m
    assert len(v)==8 and all(k.endswith(('housing','wheel')) for k in v)
    module=one('module',variant=case)
    close(delta,module['net_vs_S60'])
    for prefix in ('RF_','LF_','RB_','LB_'):
        corner=sum(float(r['kg']) for r in s if r['role']!='retire' and r['id'].startswith(prefix))
        close(corner,module['corner'])
        close(4*(corner-6.64872248),module['net4_vs_G64_cartridges'])
    for r in rows('mass'):
        if r['case']==case:
            close(sum(float(r[k]) for k in ('chassis_l42','head_delta','provision'))+delta,r['kg'])
    weights[case]=float(one('mass',case=case,pose='park',head='high',case_mass='trial')['kg'])
    print(case,'kg/corner, net vs S60, trial, without relay credit',round(corner,5),round(delta,5),round(weights[case],5),one('mass',case=case,pose='park',head='high',case_mass='noRelayCredit')['kg'])
with Path(__file__).with_name('slope68.csv').open()as f:cycles=list(csv.DictReader(f))
assert len(cycles)==18 and sum(float(r['seconds'])for r in cycles)==10800
slope=sum(float(r['motion_Wh_per_kg'])for r in cycles)
fixed=3*(9.6+27.192+(60-21+2.16+2*2.8*.6**2+24)/.89)+sum(float(r['release_or_idle_Wh'])for r in cycles)
weights['UK']=130.72775325
for case,kg in weights.items():
    r=one('power',case=case,contact='trial',route='mixed3',bus_aux='24',condition='mild')
    demand=fixed+kg*slope
    close(kg,r['kg'])
    close(demand,r['drive_Wh'])
    close(666.835472-demand,r['drive_margin'])
    print(case,'traction Wh, upstream continuous reduction W needed',round(demand,4),round((demand-666.835472)/3,4))
print('B savings vs UK kg and Wh',round(weights['UK']-weights['B'],4),round((weights['UK']-weights['B'])*slope,4))
print('Mass-only saving required, kg at assumed slope (extrapolation)',round((fixed+weights['B']*slope-666.835472)/slope,3))

