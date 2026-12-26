"""Self-contained digital review checks. Never consumed by a robot."""
from core import *
from collections import Counter
from decimal import Decimal
from math import isclose
def table(n):return read(D/(n+'.csv'))
def lines(n,stage):return [a for a in table(n)if a['stage']==stage]
def check(n,stage,count,bad=0):
    r=lines(n,stage)
    assert len(r)==count and sum(int(a['hits'])>0 for a in r)==bad,(n,stage)
assert __debug__
assert len(table('parts'))==331
assert len(table('combined'))==2343
assert Counter(r['source']for r in table('combined'))=={'S38b unchanged':2301,'G39 fixed':10,'S39 controller':32}
assert len(table('basis'))==2337
assert len(table('replacement'))==78
assert len(table('seed'))==62 if (D/'seed.csv').exists() else len(zipfile.ZipFile(D/'seed.zip').namelist())==62
assert len(table('contact'))==82 and all(abs(float(t['seat_gap_mm']))<1.e-6 for t in table('contact'))
check('seat','seat',331)
check('seat','M5 tab',32)
check('seat','M3 cover',16)
assert sum(int(r['candidates'])for r in lines('seat','seat'))==331*330//2
assert sum(int(r['narrow'])for r in table('seat'))==797
for st,num,bad in [('open cage short bit',56,0),('open cage straight bit',56,12),('panel release',88,0),('stud approach',16,0),('tab approach',16,0),('M3 disengage 4.25',16,0),('early lug',2,0),('late lug',2,2),('wrong foot after lug',4,2),('detached foot first',4,0),('S38 backfit',32,0),('M4 tool full',12,4),('vertical holder bit full',6,6),('early vertical bit full',6,0)]:check('access',st,num,bad)
for st,qty in [('guide and controller',42),('against station separately',42),('L16 directly on stand',20),('late guide versus breaker',7),('last leg across pull',4)]:
    check('interface',st,qty,{'L16 directly on stand':4,'late guide versus breaker':3,'last leg across pull':4}.get(st,0))
check('front','bridge only',177)
check('front','front hull',1)
bad=[r for r in table('order')if int(r['hits'])]
assert len(bad)==16 and all(r['stage']=='post cross-hole 0.35'for r in bad)
ids=[i for r in table('lots')for i in r['ids'].split()]
assert Counter(ids)==Counter(i['id']for i in table('parts'))
assert sum(Decimal(a['partial_reference_usd'])for a in table('lots')if a['partial_reference_usd']!='TBD')+9==Decimal('177.52')
assert sum(Decimal(a['reference_USD'])for a in table('stock'))==Decimal('398.81')
assert sum(int(a['installed_mm'])for a in table('cuts'))==5072
assert all(float(a['remaining_mm'])>=0 for a in table('cuts'))
assert abs(sum(float(r['grams'])for r in table('change-mass'))-80.422)<.002
assert len(table('skin'))==10
with zipfile.ZipFile(D/'skin.zip') as z:
    assert len(z.namelist())==10
    for r in table('skin'):
        assert r['hash']==hashlib.sha256(z.read(r['id']+'.stl')).hexdigest() and float(r['brim8_edge'])>=15.725 and float(r['height'])<=256
for f in D.glob('*.csv'):
    for row in read(f):
        assert None not in row and None not in row.values(),f
        assert row.get('release','0')=='0',f
assert len(read('vehicle-delta.csv'))==15
assert all(r['release']=='0'and None not in r for r in read('vehicle-delta.csv'))
for item,n in [('Fixture39',331),('change-set',42)]:
    r=table(item+'-step')
    assert len(r)==n and max(float(a['rel'])for a in r)<.00001
if '--readback'in sys.argv:
    m=readin(D/'parts.csv',D/'Fixture39.zip')
    whole=readin(D/'combined.csv',D/'parked.zip')
    z=zipfile.ZipFile(D/'change-set.zip')
    new=data(D/'change-set.zip','assembly')
    assert len(new)==42
    names=[r['id']for r in table('replacement')if r['action']=='candidate']
    for k,v in zip(names,new):
        assert np.max(abs(bb(v)-bb(whole[k])))<.002
        assert abs(v.Volume()-whole[k].Volume())<.05
    assert all(x.isValid() for x in m.values())
print('S39 digital checks only. 331 stand, 2343 parked, 42 changes, 8 quarters + 2 coupons, 22 lots. No release.')
