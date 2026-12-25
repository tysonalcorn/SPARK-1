"""Validate standalone G37 outputs, including the expected negative controls."""
import csv,hashlib,io,zipfile
from pathlib import Path
from collections import Counter
import sys
from math import isclose
if not __debug__:raise RuntimeError('Assertions required')
root=Path(__file__).resolve().parent
p=Path(sys.argv[1])if len(sys.argv)>1 else root/'results'
def read(path):return list(csv.DictReader(path.read_text().splitlines()))
def r(x):return read(p/(x+'.csv'))
def neg(x):return Counter(t['stage']for t in r(x)if int(t['hits']))
for name in ['initial','loss','received','merged','wheel-staging','wheel-gauges']:
    assert not neg(name),name
assert len(r('wheel-staging'))==58 and len(r('wheel-gauges'))==56
assert neg('fit')=={'base anchor tool':4,'base anchor head':4}
assert neg('station-X')=={'inside socket 0.5':2,'old forward stops at 405':2}
assert (len(r('station-X')),len(r('fit')))==(152,151)
assert len(r('guard-checks'))==20 and sum(neg('guard-checks').values())==4
assert len(r('index'))==264
assert sum(float(t['pin_bar_mm3'])>0 for t in r('index'))==27
assert sum(float(t['pin_bridge_mm3'])>0 for t in r('index'))==26
assert len(r('interlock'))==36
for t in r('interlock'):
    q,x=float(t['dz']),float(t['dx'])
    assert float(t['all_case_gap_x_mm'])>=72.7
    assert float(t['pin_vs_barrel_mm3'])==0
    if q==0:assert (abs(x-405)<.3)==(float(t['plunger_vs_strap_mm3'])==0)
    if q==.2:assert float(t['receive_key_vs_pin_mm3'])>0
t=r('drop')
assert sum(float(a['prior_pin_mm3'])>0 for a in t)==5
assert len(t)==42 and sum(int(a['conflicts'])for a in t)==0
assert min(float(a['revised_pin_gap'])for a in t)>.239
assert sum(int(a['moving'])*int(a['against'])for a in t)==2840096
runs=r('support')
for kind in ['B','X','X2']:
    trial=[x for x in runs if x['name']==kind and x['fault']=='blade']
    assert sum(int(x['trials'])for x in trial)==1624 and all(int(x['adverse_fail'])==0 for x in trial)
assert all(int(x['no_polygon'])==262 for x in runs if ' and ' in x['fault'])
assert all(float(x['gap_mm'])>=2.05 for x in r('growth')if x['variant']=='B')
assert [int(t['hits'])for t in r('N20')]==[13,32]
assert len(r('steps'))==2592 and len(r('arrest'))==54
assert len(r('passage'))==10 and len(r('fixture70'))==48
assert abs(float(r('passage')[0]['center_Y'])+35.4087448)<.0001
assert min(float(a['margin_Nm'])for a in r('steps')if a['version'].endswith('48'))>5
assert min(float(a['asym_margin_Nm'])for a in r('steps')if a['version'].endswith('24'))<0
assert len(r('mount'))==8
assert len(r('port-checks'))==63 and not neg('port-checks')
assert len(r('port-passage'))==10
for t in r('port-passage'):
    assert float(t['old_mm3'])>0 and (float(t['new_mm3'])>0)==(float(t['offset_y'])>4.45)
for off,positive in [(80,False),(50,True)]:
    x=[a for a in r('roll-transfer') if a['model']=='drive only'and float(a['y_mm'])==off]
    assert len(x)==4 and all((float(a['margin_N'])>0)==positive for a in x)
assert len(r('circulation'))==20
assert all(float(a['added_here_s'])==0 for a in r('circulation'))
assert any(float(x['with_050_distortion_mm'])<0 for x in r('foundation')if x['variant']=='riser')
for k in p.glob('*.csv'):
    tab=read(k)
    assert tab
    assert all(row.get('release','0')=='0'for row in tab)
if (root/'increment.csv').exists():
    items=read(root/'increment.csv')
    assert len(items)==46 and all(t['cost_disposition']=='EXCLUDED'for t in items)
    assert len([r for r in items if r['extended_price']!='TBD'])==4
n=0
for name,count in [('adapter',48),('capture',365),('guard',10),('revisionB',371),('benchX',49),('portsX2',67)]:
    data=r(name)
    assert len(data)==count
    with zipfile.ZipFile(p/(name+'.zip'))as z:
        assert z.testzip()is None
        assert z.read(name+'.csv')==(p/(name+'.csv')).read_bytes()
        for kind,size in Counter(row['view']for row in data).items():
            assert len(z.read(kind+'.brep'))>0 and b'SPARK-1'in z.read(kind+'.step')
            n+=size
            if '--readback' in sys.argv:
                import cadquery as cq
                parts=cq.Shape.importBrep(io.BytesIO(z.read(kind+'.brep'))).Solids()
                rows=[a for a in data if a['view']==kind]
                assert len(parts)==size and len({a['id']for a in rows})==size
                for m,record in zip(parts,rows,strict=True):
                    assert m.isValid()and abs(m.Volume(1e-7)-float(record['volume']))<.01,record['id']
print('Checked',n,'view instances, 6 CAD archives, sampled mechanics and required negative controls')
