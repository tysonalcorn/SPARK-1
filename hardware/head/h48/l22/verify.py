"""Read-only independent table, source, negative-control and archive checks for L22."""
import csv,hashlib,io,zipfile,ast
from pathlib import Path
from decimal import Decimal
def read(name):return list(csv.DictReader(open(name+'.csv')))
def zero(rows,tag='hits'):return all(float(q[tag])==0 for q in rows)
def ids(file):
    with zipfile.ZipFile(file+'.zip')as z:
        assert z.testzip() is None
        names=z.read('order.txt').decode().splitlines()
        assert 'assembly.brep'in z.namelist() and len(set(names))==len(names)
        return set(names)
for p in Path('.').glob('*.py'):ast.parse(p.read_text())
for p in Path('.').glob('*.csv'):
    for q in csv.DictReader(p.open()):assert q.get('release','0') in ['','0','0.0'],p
v=ids('vehicle');b=ids('bench');s=ids('joint')
assert [len(x) for x in (v,b,s,v&b)]==[1951,702,1964,669]
for d in [v,b,s]:
    assert sum(k.startswith('H9_GV_led_')for k in d)==56
    assert {'H9_GV_opal','H9_IR_lens_front','H9_IR_UB0234_OV2710','H9_IR_privacy_disc','H9_Flexible_antenna_stem','H9_Integral_antenna_cap','H9_GL_guard_PC','H9_GV_AZ_FS0403_FB','H9_GV_EL_FS0403_FB'}.issubset(d)
m={q['id']:q for q in read('mass')}
assert abs(sum(float(q['grams'])for k,q in m.items()if k in v)-4751.543942)<.001
assert abs(sum(float(q['grams'])for k,q in m.items()if k in b and q['scope']!='workholding')-3775.456414)<.001
used=[k for r in read('delta') if r['features']for k in r['features'].split(' | ')]
assert len(used)==len(m)==len(set(used)) and set(m)==set(used)
assert len(read('fit'))==289 and zero(read('fit'),'mm3')
assert len(read('exchange'))==83 and max(float(r['diff'])for r in read('exchange'))<.003
a=read('access');early=[r for r in a if r['order']=='stage']
lower={'frame top','offboard stays','drive feet'}
q=[r for r in early if r['step'] in lower and r['build']=='vehicle']
assert len(q)==48 and zero(q)
assert len(early)==210 and sum(int(r['hits'])>0 for r in early)==2
assert len([r for r in a if r['order']=='short key'])==38 and zero([r for r in a if r['order']=='short key'])
wire=read('wire-check')
assert len(wire)==67 and zero([q for q in wire if q['case']in ['placed','table','preassembled']])
assert sum(int(x['hits'])>0 for x in wire if x['case']=='radial')==12
assert len(read('turns'))==2883 and len(read('eye'))==36 and zero(read('eye'))
assert sum(float(x['mm3'])>1e-5 for x in read('clearance'))==2
u={q['case']:q for q in read('bay')}
assert [int(u[k]['hits'])for k in ('tall','low','plug','plug Y 48 margin 4','plug Y 48 margin 5','axial insertion 0.35')]==[59,66,2,0,1,1]
assert zero([u['outer radial allowance split'+str(i)]for i in [-1,1]])
assert len(read('s44-delta'))==600
assert len(read('joint-fit'))==97 and sum(int(q['narrow'])for q in read('joint-fit'))==567 and zero(read('joint-fit'))
assert len(read('coordination'))==65 and max(float(q['mm3_delta'])for q in read('coordination'))<.001
assert len(ids('finish'))==132 and len(read('masks'))==60
assert max(abs(float(q['delta']))for q in read('colour-split'))<.001
assert len(read('studio-step'))==132 and max(float(q['mm3_delta'])for q in read('studio-step'))<.001
assert len(read('brake'))==15 and all(min(float(q['case_radial']),float(q['spool_radial']))<0 for q in read('brake'))
assert len(read('balance-yaw'))==144 and len(read('ee44-yaw'))==108
print('Verified L22 analytical checks, clearance failures and display grouping. No physical qualification.')
