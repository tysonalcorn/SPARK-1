"""Fast local consistency audit. --cad also checks STEP and BREP volume and validity."""
import csv, io, sys, zipfile, tempfile
from pathlib import Path
from decimal import Decimal as D
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
R=Path(sys.argv[1]) if len(sys.argv)>1 and not sys.argv[1].startswith('--') else HERE/'results'
def table(file):
    data=list(csv.DictReader(file.open()))
    assert data and all(None not in b and None not in b.values() and b.get('release','0')=='0' for b in data),file
    return data
d={p.stem:table(p) for p in R.glob('*.csv')}
for k,n in dict(seated=2066,changes=41,checks=660,views=313,**{'stand-checks':370,'anchor-ids':38,
        'sensor-state':2161,'support':36,'service-load':72,'contact':144,'registration':140,
        'stop-sensitivity':24,'foundations':720,'energy':384,'phases':304,'power':1152,
        'contact-drive':1152,'sensor-budget':432,'head-profiles':243,'head-edges':57}).items():
    assert len(d[k])==n,(k,len(d[k]))
for key in ('seated','sensor-state','anchor-ids','head-profiles'):
    assert len(set(b['id']for b in d[key]))==len(d[key])
assert Counter(b['role']for b in d['changes'])==dict(vehicle=10,service=11,remove=20)
assert abs(sum(float(b['kg'])for b in d['changes'] if b['role']!='service')-.4553805)<1.e-6
assert Counter(b['view']for b in d['views'])==dict(delta=21,entry=146,retained=146)
p=[b for b in d['checks'] if b['mode']=='park']
assert len(p)==141 and sum(int(b['tested'])for b in p)==580 and not any(int(b['hits']) for b in p)
assert {b['key']for b in d['checks']if b['mode']=='pilot bias' and int(b['hits'])}=={'L0.081','L0.1','R0.081','R0.1'}
for key in ['sensor other','sensor internal','split cage','thread slots','extra 405 bound','anchor pull','anchor wrist','before rails']:
    selected=[b for b in d['stand-checks']if b['stage']==key]
    assert selected and not any(int(b['hits']) for b in selected)
bad={(b['load'],b['fault']):int(b['unsupported']) for b in d['support']}
assert not bad['guided','primary off'] and not bad['guided','common bench lost']
assert bad['snag','common bench lost']==1211 and bad['guided','both paths lost']==1624
for b in d['energy']:
    assert abs(float(b['Wh'])+float(b['margin_Wh'])-432)<.0001
    if b['case'] in ('0','47'):
        rows=[r for r in d['phases']if r['case']==b['case'] and r['scenario']==b['scenario']]
        assert abs(sum(float(r['Wh'])for r in rows)-float(b['Wh']))<1.e-4
assert sum(int(b['capacity_only'])for b in d['energy'])==196
assert all(float(b['traction_W'])>85 and not int(b['electrical_only']) for b in d['power']if b['state']=='roll')
assert max(float(b['stress_MPa'])for b in d['contact'])>527
assert sum(int(b['all_positive'])for b in d['registration'])==15
assert Counter(b['path'] for b in d['head-profiles'])=={'keep unresolved':122,'ring geometry':65,
    'pin geometry':20,'thin profile':26,'inspect section':10}
assert sum(D(b['comparison_USD'])for b in table(HERE/'delta.csv')if b['charge']=='stock')==D('740.76')
money={b['lot']:D(b['partial_usd'])for b in table(ROOT/'procurement'/'allowances.csv')}
assert sum(money[x]for x in ('LOT-ARM','LOT-BASE','LOT-POST'))==D('4672.96')
assert sum(money.values())==D('9196.34')
for k,n in [('circulation',2880),('whole-drag',2304),('staggered',73),('staggered-ids',16),('front-fit',60),('front-ray',120),('mistiming',120)]:
    assert len(d[k])==n
s=d['staggered']
assert all(not r['hits'] for r in s if not r['mode'].startswith('driver ') and r['mode']!='leaf off 4.50')
assert sum(bool(r['hits'])for r in s)==10
for k in ('lock_M8_L','rear_1_spacer'):
    assert max(float(x['interference_mm3'])for x in d['mistiming'] if x['stop']==k and x['body']=='A30')>70
assert max(float(r['door_s'])for r in d['circulation'])<42.352
assert min(float(r['door_s'])for r in d['circulation'])>42.351
for profile,expected in [('regular A',0),('regular B',0),('delayed A',48),('delayed B or C',4),('delayed B or C plus 30 min and export',0)]:
    subset=[x for x in d['circulation'] if x['allocation']=='all incremental' and x['profile']==profile and float(x['increment_kg'])==.162144]
    assert len(subset)==48 and sum(int(x['capacity_only'])for x in subset)==expected
for x,hit in [(194,0),(185,1)]:
    angles=[r for r in d['front-ray']if abs(float(r['angle_deg']))==6.35 and int(r['X'])==x and int(r['radius_mm'])==300]
    assert len(angles)==2 and all(int(r['angular_and_pupil_check'])==hit for r in angles)
if '--cad' in sys.argv:
    import cadquery as cq
    with tempfile.TemporaryDirectory()as folder,zipfile.ZipFile(R/'structure.zip')as z:
        for tag in ['delta','entry','retained']:
            brep=cq.Shape.importBrep(io.BytesIO(z.read(tag+'.brep')))
            step=Path(folder)/(tag+'.step')
            step.write_bytes(z.read(step.name))
            geom=cq.importers.importStep(str(step)).val()
            manifest=[b for b in d['views'] if b['view']==tag]
            assert geom.isValid() and brep.isValid() and len(geom.Solids())==len(brep.Solids())==len(manifest)
            assert abs(sum(v.Volume() for v in geom.Solids())-sum(float(b['mm3'])for b in manifest))<.1
        a=cq.importers.importStep(str(R/'anchors.step')).val()
        assert a.isValid() and len(a.Solids())==38
    b=cq.importers.importStep(str(R/'staggered.step')).val()
    assert b.isValid() and len(b.Solids())==16
    print('STEP and BREP reimport passed. Views overlap, do not sum them.')
print(len(d),'result tables,',sum(map(len,d.values())),'records. Holds reproduced. No physical qualification.')
