"""Offline release-veto and arithmetic checks, with STEP readback."""
from pathlib import Path
from decimal import Decimal
import csv,sys
import cadquery as c
assert __debug__
d=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'results'
def read(q):
    with q.open() as f:x=list(csv.DictReader(f))
    assert x and all(None not in t and None not in t.values()and t['release']=='0' for t in x)
    return x
r={p.stem:read(p)for p in d.glob('*.csv')}
assert len(r)==33 and sum(map(len,r.values()))==2651
for t in r['totals']:
    phases=[q for q in r['phase']if q['profile']==t['profile']]
    assert abs(sum(float(q['seconds'])for q in phases)/3600-float(t['h']))<.00001
    assert abs(sum(float(q['rail_Wh'])for q in phases)-float(t['rail_Wh']))<1e-5
    for z in phases:
        i=float(z['amps'])
        assert abs(i*float(z['Vin'])*.9-float(z['rail_W']))<.0001
        assert abs(float(z['Vin'])+.35*i+1-42)<.0001
for q in r['payload']:
    assert abs(float(q['Wh'])-sum(float(q[k])for k in ('rail_Wh','converter_Wh','other_loss_Wh')))<.00001
for q in r['narrow-energy']:
    assert abs(float(q['Wh'])+float(q['margin_Wh'])-2880*.8*float(q['u']))<1e-5
assert [int(q['met'])for q in r['attended-summary']]==[0,0,0,0,0,84,84,84]
assert len(r['crosscheck'])==64 and max(float(q['largest_discrepancy'])for q in r['crosscheck'])<1e-5
assert [int(q['conflicts']) for q in r['access']if q['condition']=='bare']==[8,16,18,20,27,36,40,75]
assert [int(q['hits']) for q in r['narrow-space']if q['case']=='B60T_5_draw']==[2,0]
assert all(float(q['pack_interference_mm3'])>0 for q in r['offset']if q['part']=='grip_extra8')
assert len(r['offset'])==15 and sum(float(x['intersection_mm3'])>0 for x in r['witnesses'])==514
assert len(r['hermes-carry'])==72
for s,m in [('target',48.57733),('inherited',-1.08187),('regulated',-136.96956)]:
    assert abs(min(float(t['upper_margin_Wh'])for t in r['hermes-split'] if t['case']==s)-m)<1e-4
for t in r['hermes-thermal']:
    assert abs(sum(float(t[k])for k in ('peak_I2R_W','peak_series_drop_W','peak_aux_W','peak_DCDC_loss_W'))-float(t['peak_path_loss_W']))<1e-5
assert len(r['l21-hermes'])==84 and len(r['l21-thermal'])==16
for k,z in [('B60',84.46034),('N40',88.19367),('N60',73.52701)]:
    h=next(a for a in r['l21-hermes'] if a['pack']==k and float(a['pack_z_mm'])==460 and float(a['load_kg'])==.5 and float(a['other_kg'])==10 and float(a['incremental_control_kg'])==0)
    assert abs(float(h['maximum_bare_z'])-z)<.0001 and float(h['z_if103_mm'])>300
for item,n in [('loose',4),('guarded',8),('offset',2),('narrow',2)]:
    a=c.importers.importStep(str(d/(item+'.step'))).val()
    assert a.isValid()and len(a.Solids())==n and all(x.Volume()>0 for x in a.Solids())
b=read(Path(__file__).parent/'delta.csv')
assert len(b)==26==len(set(q['id'] for q in b))
for q in b:
    assert q['canonical']=='EXCLUDED'
    if q['unit_USD']=='TBD':assert q['extended_USD']=='TBD'
    else:assert Decimal(q['qty'])*Decimal(q['unit_USD'])==Decimal(q['extended_USD'])
print('33 tables and 2651 result rows, 26 excluded comparisons, 4 STEP studies. No physical release.')
