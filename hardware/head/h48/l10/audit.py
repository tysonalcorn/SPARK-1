"""Fast table checks, without CAD generation. Optional external 712-line reference."""
from pathlib import Path
from collections import Counter
from decimal import Decimal
import csv,sys,hashlib,zipfile
D=Path(__file__).resolve().parent
def rows(name,n=None):
    data=list(csv.DictReader((D/name).open()))
    assert n==None or n==len(data),(name,len(data))
    return data
def checkfile(name):
    with zipfile.ZipFile(D/name)as f:
        assert f.testzip()==None and set(f.namelist())=={'parts.brep','parts.txt'}
        return f.read('parts.txt').decode().splitlines()
assert checkfile('design/L10.zip')==[r['id']for r in rows('design/change.csv',63)]
assert checkfile('neck/K10.zip')==[r['id']for r in rows('neck/register.csv',2)]
assert not any(float(r['common'])>1.e-5 for r in rows('check/pairs.csv',307)+rows('check/payload.csv',8))
assert [r['case']for r in rows('check/access.csv',55)if int(r['count'])]==['D4 closed -47.5','D4 closed 47.5']+[f'root closed {y} {z}'for y in [-125,125]for z in [658,684]]
assert len(rows('neck/joints.csv'))==429 and len(rows('neck/access.csv'))==220 and len(rows('neck/threads.csv'))==640
assert {r['case']for r in rows('check/bay.csv',9)if float(r['overlap_mm3'])}=={'lift_installed','fixture_if_installed'}
assert Counter(int(r['radius']) for r in rows('check/raised.csv',50))=={500:31,1000:16,2000:3}
for row in rows('check/blind.csv',72)+rows('check/challenge.csv',72):
    assert int(row['misses'])==({350:33,400:38,500:41,1000:22,1500:14,2000:10}[int(row['radius'])]if row['load']=='tall'else 0)
for row in rows('check/depth.csv',144):
    assert int(row['cover_hits'])==627
    if row['load']!='tall':assert not int(row['blocked'])
assert max(int(r['blocked'])for r in rows('check/eye.csv',432))==49
bill=rows('order-index.csv',288)
vehicle=[r for r in bill if r['scope']=='Vehicle']
assert len(vehicle)==279 and sum(r['extended_price']=='TBD'for r in vehicle)==232
ids=[i for r in bill for i in r['cad_ids'].split('|')if i]
assert len(ids)==len(set(ids))==866
assert sum(Decimal(r['order_usd'])for r in rows('head-offers.csv',85)if r['order_usd']!='TBD')==Decimal('487.4029')
assert sum(Decimal(r['extended_price'])for r in rows('survey-delta.csv',23) if r['currency'])==Decimal('74.90')
assert sum(int(r['cad_records'])for r in rows('survey-delta.csv'))==63
if len(sys.argv)>1:
    p=Path(sys.argv[1])
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='e4e2b4c2443b7e2591563097348b3f8d2cd4b88d04e4a97ec692130f59ad3a5c'
    src={r['line_id']:r for r in csv.DictReader(p.open())}
    assert len(src)==712
    for r in bill:
        assert all(r[k]==v for k,v in src[r['line_id']].items())
    with (p.parent/'validation/bom-occurrences.csv').open()as f:
        owners={r['cad_id']:r['line_id']for r in csv.DictReader(f)}
    assert len(owners)==2033
    assert all(owners[i]==r['line_id']for r in bill for i in r['cad_ids'].split('|')if i)
tight={(r['test'],int(r['radius'])):int(r['neither'])for r in rows('check/short.csv',23)}
assert [tight[k,350]for k in ('high_reference','level_reference','low_short','outboard','inset3')]==[57,61,22,0,0]
assert tight['inset3',325]==12 and tight['outboard',300]==27
print('L10 reference checks passed')
