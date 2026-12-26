"""Audit the offline EE42 results without upstream archives or any hardware."""
from pathlib import Path
import csv, sys
from decimal import Decimal
import cadquery as cq
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
assert __debug__
def read(k):
    with k.open() as f:
        a=list(csv.DictReader(f))
    assert a and all(None not in x and None not in x.values() and x['release']=='0' for x in a),k
    return a
data={f.stem:read(f) for sub in ('checks','data') for f in (p/sub).glob('*.csv')}
assert len(data)==17 and sum(map(len,data.values()))==4293
assert data['mech'][0]['balanced']=='0' and data['mech'][0]['one_side']=='48'
assert [int(x['accepted_math'])for x in data['g42']]==[288,240,192,144]
for profile in ['combined','high']:
    cycles=[x for x in data['phase'] if x['profile']==profile]
    assert len(cycles)==28 and abs(sum(float(x['seconds'])for x in cycles)/60-469.3785587)<.00001
    for x in cycles:
        i,v,w=map(float,(x['amps'],x['net_V'],x['load_W']))
        assert abs(i*v-w)<1e-5 and abs(42-i*.35-1-v)<1e-5
        assert abs(i*42*float(x['seconds'])/3600-float(x['Wh']))<1e-5
    for x in data['overlap']:
        if x['profile']!=profile:continue
        assert abs(float(x['minutes'])-469.3785587)<.0001
        if x['moving_scan_uplift']=='0' and x['door_fraction']=='0':
            r,=[b for b in data['payload']if b['profile']==profile and b['pack']=='N60' and b['ohm']==x['R'] and b['allowance_V']=='1' and b['extra_W']==x['extra_W']]
            assert abs(float(x['payload_Wh'])-float(r['Wh']))<.00001
a=data['overlap'][-1]
assert abs(float(a['N60_margin'])-17.819144)<.0001 and a['attended_N40_14_cases_ok_energy']=='13'
assert all(int(x['hits'])==int(x['stage'] in ('drop 0.81','shoulder stop','front veto','rear veto','lift veto','lid retained veto')) for x in data['clearance'])
assert all(int(x['hits'])==int(x['envelope'] in ('through_axis','glove_40'))for x in data['tool'])
for item,count in [('housing',42),('sequence',42),('keys',2)]:
    shape=cq.importers.importStep(str(p/'checks'/(item+'.step'))).val()
    assert shape.isValid() and len(shape.Solids())==count
    if count==42:
        rows=[x for x in data['housing-index']if x['pose']==item]
        assert len(rows)==42 and abs(sum(float(x['volume_mm3'])for x in rows)-shape.Volume())<.01
if (p/'delta.csv').is_file():
    b=read(p/'delta.csv')
    assert len(b)==34==len(set(x['id']for x in b))
    for x in b:
        assert x['canonical']=='EXCLUDED'
        if x['catalog_USD']=='TBD': assert x['extended_USD']=='TBD'
        else: assert Decimal(x['catalog_USD'])*Decimal(x['qty'])==Decimal(x['extended_USD'])
print('EE42 digital checks only: 17 tables, 4293 rows, 3 STEP poses. All decisions held.')
