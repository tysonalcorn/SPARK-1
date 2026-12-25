"""Fail-closed consistency checks for bundled G36 results. Standard library only."""
from pathlib import Path
from decimal import Decimal
import csv
import zipfile
import xml.etree.ElementTree as ET
if not __debug__:raise RuntimeError('Assertions required')
d=Path(__file__).resolve().parent
def read(rel):
    with (d/(rel+'.csv')).open(newline='')as f:
        return list(csv.DictReader(f))
def rows(k):
    return read('results/'+k)
def one(k,**match):
    r,=[r for r in rows(k)if all(r[i]==v for i,v in match.items())]
    return r
acts=rows('actions')
assert len(acts)==304 and len([r for r in acts if r['challenge']=='0'])==245
assert not any(int(r['hits'])for r in acts if r['challenge']=='0')
assert one('actions',stage='prior high challenge')['volume_mm3']=='792.0'
assert len(rows('pitch'))==42 and not any(int(r['conflicts']) for r in rows('pitch'))
for s in 'RL':
    assert one('pilot',side=s,advance='0',bias='0.08')['blocked']=='0'
    assert one('pilot',side=s,advance='0',bias='0.081')['blocked']=='1'
assert len(rows('track'))==16240
assert one('retention',fault='bed',variant='guarded')['unsupported']=='0'
assert one('retention',fault='common bench',variant='guarded')['unsupported']=='1624'
assert one('retention',fault='both cages',variant='high_snag')['unsupported']=='1079'
assert len(rows('mission'))==1920 and len(rows('steps'))==864
assert one('schedule',plus='0.0',profile='delayBC30_export',assumption='included')['negative']=='48'
assert one('wheel',pair_increment='4.0',share='0.9',rise='6.35')['negative']=='48'
assert one('wheel',pair_increment='4.0',share='0.7',rise='6.35')['negative']=='0'
h=read('headroute/inspection')
assert len(h)==90 and sum(int(r['booleans'])for r in h)==1364
assert sum(int(r['intersections'])for r in h)==len(read('headroute/overlaps'))==49
for r in h:
    if r['stage'].startswith('G36 ')and not any(t in r['stage']for t in ['pilot drift','coarse gate','yaw']):
        assert int(r['intersections'])==0,r
assert len(read('drive/fit'))==102 and len(read('drive/sill'))==84
assert len(read('slides/demand'))==32
deltas=read('increment')
assert len(deltas)==13 and all(r['cost_disposition']=='EXCLUDED'for r in deltas)
assert sum(Decimal(r['extended_price'])for r in deltas if r['currency'])==Decimal('5.20')
assert {r['id']for r in read('station-map')}=={r['id']for r in rows('hardware')}
assert len(rows('hardware'))==len(read('station-map'))==36
with zipfile.ZipFile(d/'results/station.zip')as z:
    assert z.testzip()is None and z.read('station.csv')==(d/'results/station.csv').read_bytes()
    assert len(z.namelist())==7
    for v,n in [('at_dock',81),('captured',77),('core_loss',65)]:
        assert len([r for r in rows('station')if r['view']==v])==n
        assert all(v+'.'+ext in z.namelist()for ext in ['step','brep'])
for p in d.rglob('*.csv'):
    with p.open(newline='')as f:
        for r in csv.DictReader(f):
            assert None not in r and None not in r.values(),p
            if 'release'in r:assert r['release']=='0',(p,r)
ET.parse(d/'station.svg')
print('G36 checks passed. Review only. No service or motion release.')
