"""Check ordered exchanges and hold witnesses. Does not replace rebuilding the model."""
from core import *
def C(n):return list(csv.DictReader(open(n+'.csv')))
assert len(C('mass'))==len(C('map'))==715
assert abs(sum(float(q['g'])for q in C('mass'))-7146.768071)<1e-3
assert len(C('fit'))==251 and not any(float(q['mm3'])for q in C('fit'))
assert len(C('whole-turn'))==64 and not any(float(q['mm3'])for q in C('whole-turn'))
assert len(C('turns'))==2883 and len(C('exchange'))==67 and max(float(x['diff'])for x in C('exchange'))<.003
assert len(C('delta'))==19
acc=C('access')
assert len(acc)==326 and all(q['hits']=='0'for q in acc if 'late'not in q['case'])
low=[q for q in acc if q['phase']in ('1 stay','3 post','4 bridge')]
assert len({q['id']for q in low})==16 and len([q for q in low if 'late'not in q['case']])==48
assert sum(int(q['hits'])>0 for q in low)==14
assert len(C('dock-access'))==78 and sum(int(q['hits'])>0 for q in C('dock-access')if 'late'not in q['stage'])==0
R=C('rotary')
assert len(R)==55 and len([q for q in R if q['case']=='placed'and q['hits']=='0'])==12
assert [r['hits'] for r in R if r['case']=='through bore']==['0','0','0','1','1']
assert len([q for q in R if q['case'].startswith('opposed')and q['hits']=='0'])==2
assert all(q.get('release','0')=='0'for n in ('fit','mass','limits','balance','delta','access','reactions','rotary','whole-turn','turns','exchange','desk','dock-access','map')for q in C(n))
A=unpack('integration');m={q['id']:q for q in C('mass')}
D=unpack('desk')
assert len(A)==1962 and len(D)==606 and len(set(A)&set(D))==596
assert sum(k.startswith('H9_GV_led_')for k in A)==56
assert all(k in D for k in ['H9_IR_privacy_disc','H9_IR_lens_front','H9_Flexible_antenna_stem'])
for k,q in A.items():
    if k in m:
        assert q.isValid(),k
        b=list(map(float,m[k]['bounds'].split()))
        assert max(abs(x-y)for x,y in zip(bb(q),b))<.006,k
    if k in D:
        assert abs(vol(D[k])-vol(q))<.01 and max(abs(x-y)for x,y in zip(bb(D[k]),bb(q)))<.001,k
for name in ['head','S43']:
    s=unpack(name)
    assert len(s)==(715 if name=='head'else 1965)
    common=set(A).intersection(s)
    assert len(common)==(715 if name=='head'else 1247)
    for k in common:
        assert max(abs(x-y)for x,y in zip(bb(A[k]),bb(s[k])))<.002 and abs(vol(A[k])-vol(s[k]))<.03,k
    if name=='S43':
        for k in m:
            if k not in ('crown',) and m[k]['material']=='carry':
                assert abs(vol(s['L20-'+k])-vol(A[k]))<.03,k
print('Verified L21 digital record. 1962 integrated and 606 tabletop. No release.')
