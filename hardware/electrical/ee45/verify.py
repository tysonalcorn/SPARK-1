"""Check hardware calculations and load STEP gauges from the isolated result folder."""
from pathlib import Path
import csv,sys,collections,math
import cadquery as cq
def table(p):return list(csv.DictReader(p.open()))
root=Path(sys.argv[1])
t={p.relative_to(root).as_posix()[:-4]:table(p)for p in root.rglob('*.csv')}
assert len(t)==26 and sum(map(len,t.values()))==10219
for k,rs in t.items():
    assert rs and all(None not in r and None not in r.values() and r['release']=='0' for r in rs),k
def near(x,y,d=.00002):assert abs(float(x)-y)<d,(x,y)
for name in ('','joint/'):
    by=collections.Counter((r['check'],r['moving'])for r in t[name+'pairs'] if r['interference']=='1')
    for r in t[name+'fit']:
        assert int(r['hits'])==by[r['check'],r['item']]
        if r['check']in ('service bounds','service section','seated','driver after cover','disconnect cover removed'):assert r['hits']=='0'
    assert by['former station','N40']==57 and by['OEM occupied 365','chassis']==16
    assert all(by['roll '+d,'top']==3 for d in ['0.65','-0.65'])
    assert len(t[name+'former57'])==57 and all(q['present']=='1'and q['swept_hits']=='0'for q in t[name+'former57'])
    for f,n in [('service.step',16)]+([('electronics.step',4)]if name else []):
        solids=cq.importers.importStep(str(root/name/f)).val().Solids()
        assert len(solids)==n and all(x.isValid()and x.Volume()>0 for x in solids)
    if name:assert by['bare transverse','1.1']==2 and by['electronics','N10']==17
assert len(t['positions'])==5760 and len(t['occurrences'])==1976
for r in t['positions']:
    near(r['excess_kgm'],float(r['kg'])*(float(r['z'])-300)/1000)
for r in t['peak']:
    near(r['P_W'],float(r['input_A'])*float(r['terminal_V']))
for r in t['mission']:
    near(r['N40_margin'],1152-float(r['N40_Wh']))
    near(r['N10_margin'],288*int(r['separate'])-float(r['N10_Wh']))
    if r['variant']!='panel' or r['path']!='target':continue
    subset=[p for p in t['phase'] if all(r[k]==p[k]for k in ('profile','hold','separate'))]
    near(sum(float(x['sec'])for x in subset),28162.71352)
    near(sum(float(x['sec'])*int(x['yaw'])for x in subset),5892)
    for k in ('N40_Wh','N10_Wh'):near(sum(float(x[k])for x in subset),float(r[k]))
for r in t['thermal']:near(r['dwell_s'],22270.71352)
assert all(r['above85']=='1'for r in t['thermal'])
assert len(t['S44-comparison'])==160 and len(t['pins'])==26
assert len(t['G44-handoff'])==45
for r in t['G44-handoff']:
    near(r['delta_to_G44'],2.76709079)
    near(r['EE45_kg'],float(r['G44_kg'])+float(r['delta_to_G44']))
    near(r['spare_over_bay'],110-float(r['EE45_kg']))
    near(r['N40_residual_at_rated_W'],-880)
a=table(Path(__file__).parent/'delta.csv')
assert len(a)==len({q['id'] for q in a})==15
for r in a:
    assert r['release']=='0' and r['canonical']=='EXCLUDED' and None not in r
    if r['USD_unit']!='TBD':near(r['USD_extended'],float(r['quantity'])*float(r['USD_unit']))
print('26 results tables / 10219 results / 36 gauge solids / 15 excluded rows. HOLD.')
