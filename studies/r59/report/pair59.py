"""Require simultaneous coverage of both phases at the same sampled uncertainties. Counts only, no motion."""
import csv,itertools,sys
from pathlib import Path
p=Path(sys.argv[1])
read=lambda n:list(csv.DictReader((p/(n+'.csv')).open()))
rows=read('elevator')
print('Upper bound by intersection. Matched uncertainty tuple. No trajectory or approval.')
print('heading,signed_step,grade,leading_of27,trailing_of27,intersection_of27,intersection_at34Nm')
for d,h,g in itertools.product([1,-1],[6.35,-6.35,12.70,-12.70],[0,.02]):
    test=[i for i in rows if float(i['direction'])==d and float(i['offset'])==h and float(i['grade'])==g and i['failure']=='all'and i['profile']=='circle']
    a,b=[{tuple(float(i[t])for t in ('dx','dy','skew')):i for i in test if i['phase']==tag}for tag in ['leading','trailing']]
    assert len(test)==54 and len(a)==27 and a.keys()==b.keys()
    def count(key):
        return sum(int(i[key])*int(b[k][key])for k,i in a.items())
    if abs(h)==12.7 and g==.02:assert count('feasible')==count('torque34')==0
    print(d,h,g,*[sum(int(i['feasible'])for i in q.values())for q in (a,b)],count('feasible'),count('torque34'),sep=',')
w=read('Kswaps')
q=sum(float(i['signed_kg'])for i in w)
print(len(w),'S54-K signed changes %.8f kg'%q)
k=next(r for r in read('Kmass') if r['pose']=='park_test' and r['unit']=='5')
s=next(r for r in read('mass')if r['pose']=='park_test' and r['kg_per_drive']=='5')
assert abs(float(k['kg'])-float(s['kg'])-q)<1.e-7
print('K with L32 %.6f kg, incomplete R34B %.6f, restore credit %.6f'%(float(k['kg']),float(k['kg'])-6.35481584+6.27620951,float(k['kg'])-6.35481584+6.27620951+.367))

