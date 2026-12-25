"""Offline procurement audit, EE34. Never modifies the canonical BOM."""
from collections import Counter,defaultdict
from decimal import Decimal as D
from pathlib import Path
from math import ceil
import csv
import sys

root=Path(__file__).resolve().parents[3]
here=Path(__file__).resolve().parent
out=Path(sys.argv[1]).resolve()
assert __debug__ and not out.is_relative_to(root)
out.mkdir(exist_ok=False,parents=True)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def save(name,header,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        for row in rows:
            assert len(row)==len(header.split())
            writer.writerow([round(v,5) if isinstance(v,float) else v for v in row])


bom=read(root/'BOM.csv')
b={r['line_id']:r for r in bom if r['scope']=='Vehicle'}
assert len(bom)==712 and len(b)==591
priced={k for k,v in b.items() if v['extended_price']!='TBD'}
assert len(priced)==83 and sum(D(b[k]['extended_price']) for k in priced)==D('5662.6629')
assert Counter(v['make_buy'] for k,v in b.items() if k not in priced)=={
    'Review':248,'Buy':93,'Buy / fabricate':9,'Fabricate':120,'Print candidate':38}
occ=read(root/'validation/bom-occurrences.csv')
parts=read(root/'cad/parts.csv')
feed=read(root/'print/index.csv')
cad=defaultdict(list)
printed=defaultdict(list)
by_id={}
for p,m in zip(parts,occ,strict=True):
    assert p['id']==m['cad_id'] and p['position']==m['position']
    k=m['line_id']
    cad[k].append(p)
    by_id[p['id']]=k
for r in feed:
    assert r['qty']=='1' and r['material']=='PETG Pro'
    printed[by_id[r['id']]].append(r)
assert len(by_id)==len(occ)==2033 and len(feed)==62 and len(printed)==58
assert all(len(cad[k])==len(v) for k,v in printed.items())
assert all(len(cad[k])==int(v['cad_records']) for k,v in b.items())
assert not (printed.keys() & priced)
new=defaultdict(list)
for row in read(here/'delta.csv'):
    assert row['target'] in {x['line_id'] for x in bom}
    if row['orders']!='TBD' and row['USD_per_order']!='TBD':
        assert D(row['orders'])*D(row['USD_per_order'])==D(row['USD_extended'])
    else:
        assert row['USD_extended']=='TBD'
    if row['group']=='candidate':
        assert row['target'] not in priced
        new[row['target']].append(D(row['USD_extended']))


def route(k,r):
    if k in priced:
        return 'existing',k
    if k in printed:
        return 'historic print lot','print-cost'
    if k in new:
        return 'price candidate',k
    if k in {'FR-004','FR-005','FR-006','FR-007'}:
        return 'stock counted, machining open','ME-ST01 + ME-ST02'
    if k in {'FR-015','FR-068'}:
        return 'distinct T-nut size unconfirmed','exclude ME-ST03'
    if k.startswith('S-B24_'):
        if 'PP45' in k or 'SB50' in k:
            return 'check included plug versus mate','PWR-01 + PWR-05'
        return 'replace only with approved pack carrier','battery retention'
    if k.startswith('S-E25_'):
        return 'nest support plates once','LOOM-04'
    if k.startswith('S30-B') and r['make_buy']=='Fabricate':
        i=int(k[-3:])
        if i in (18,19):
            return 'PCB bare panel','two board lot'
        if i==97:
            return 'separate PCB scope open','isolator'
        if i==72:
            return 'verify horn included before fabrication','servo kit'
        if i in (45,48,63,95):
            return 'optical process open','optics'
        if i in (53,54,58,60,70,79,82,98,99,100,101,102,104,113,136,146,149,151,152,159,166,167):
            return 'specialty material open','soft goods and wire'
        return 'machining scenario','optical supports' if i<87 else 'compute and mast' if i<107 else 'pitch' if i<129 else 'yaw' if i<156 else 'covers and guards'
    if k=='S30-N01':
        return 'machining scenario','neck'
    if k=='E-PCBA':
        return 'PCB assembly service','two board lot'
    if r['make_buy']=='Buy':
        if k.startswith('S30-N') or (k.startswith('S30-B') and int(k[-3:])>=171):
            return 'pool pending exact form and strength','head hardware'
        return 'request part and quote',k
    if r['make_buy']=='Buy / fabricate':
        return 'assembly pending specification',k
    return 'review geometry only',r['system']


summary=[]
jobs=defaultdict(list)
for k,r in b.items():
    reason,group=route(k,r)
    vol=sum(float(a['volume_mm3']) for a in cad[k])/1000
    if reason=='machining scenario':
        jobs[group].append((k,len(cad[k]),vol))
    summary.append([k,r['system'],r['item'],r['make_buy'],r['quantity'],r['unit'],len(cad[k]),
                    '|'.join(p['position'] for p in cad[k]) or 'none',len(printed[k]),vol if cad[k] else 'TBD',
                    reason,group,r['cost_basis'],r['extended_price'],sum(new[k]) if k in new else 'TBD'])
save('rollup','line_id system item make_buy installed unit occurrence_count positions historic_jobs solid_cm3 disposition cost_group inherited_basis inherited_USD alternate_candidate_USD',summary)
save('counts','disposition lines occurrences jobs',[(t,n,sum(q[6] for q in summary if q[10]==t),sum(q[8] for q in summary if q[10]==t)) for t,n in sorted(Counter(x[10] for x in summary).items())])
lots=[]
for col in sorted(set(r['color'] for r in feed)):
    rec=[r for r in feed if r['color']==col]
    g=sum(float(r['historic_feed_g']) for r in rec)
    h=sum(float(r['historic_seconds']) for r in rec)/3600
    for y in (.75,.85,.90,.95):
        spools=ceil(g/(1000*y))
        lots.append([col,len(rec),g,h,y,g/y,h/y,spools,spools*21.99,h/y*.2*.18,h/y*.65,len(rec)/y*10/60])
save('print-cost','color jobs feed_g hours yield_fraction adjusted_g adjusted_h spools_kg1 allowance_stock_USD electricity_USD machine_USD hands_on_h',lots)
save('print-map','line_id position cad_id color historic_g historic_s',[(by_id[r['id']],r['position'],r['id'],r['color'],r['historic_feed_g'],r['historic_seconds']) for r in feed])
scenarios=[]
for title,entries in jobs.items():
    qty=sum(x[1] for x in entries)
    vol=sum(x[2] for x in entries)
    assert all(x[1]>0 and x[2]>0 for x in entries)
    for case,y,setup,per,rate in [('basic',.55,.25,.10,65),('complex',.25,.75,.30,105)]:
        kg=vol*.00270/y
        hours=len(entries)*setup+qty*per
        scenarios.append([title,case,len(entries),qty,vol,y,kg,kg*18,setup,per,hours,rate,hours*rate,kg*18+hours*rate])
save('machining','lot case line_setups occurrences solid_cm3 yield_fraction blank_equiv_kg material_USD setup_h each_h total_h USD_h machining_USD allowance_USD',scenarios)
print(len(new),sum(sum(v) for v in new.values()),'new USD conditional')
print('print @85%',*[round(sum(r[i] for r in lots if r[4]==.85),3) for i in [2,3,5,6,7,8,9,10,11]])
for s in ('basic','complex'):
    print('equivalent',s,*[round(sum(r[i] for r in scenarios if r[1]==s),2) for i in (2,3,6,10,13)])

if len(sys.argv)>2:
    import hashlib
    src=Path(sys.argv[2])
    assert hashlib.sha256((src/'orders.csv').read_bytes()).hexdigest()=='dd6ac40b3adf6be0aa82cfc37b8086a716e99d420e183e05d6c0d3387874868c'
    assert hashlib.sha256((src/'allowances.csv').read_bytes()).hexdigest()=='5fa7f01abf3e8abdc8e0439f04d6661d911db89b68f61509e86fad4c937f4099'
    orders={r['order_id']:r for r in read(src/'orders.csv')}
    assert len(orders)==193
    assert orders['PWR-01']['demand_quantity']=='1' and orders['ME-ST01']['demand_quantity']=='1944'
    items=[]
    for k,v in new.items():
        owner=orders[k]
        assert owner['extended_price']=='TBD'
        alternate=owner['comparison_only_usd']
        if alternate:
            assert D(alternate)==sum(v)
        items.append([k,owner['pricing'],owner['demand_quantity'],alternate or 'TBD',sum(v),'same comparison' if alternate else 'new comparison'])
    save('overlap','line_id order_status demand comparison_33_USD comparison_34_USD use_once',items)
    cost=sum(D(v['partial_usd']) for v in read(src/'allowances.csv'))
    assert cost==D('9196.34')
    print('S33 orders',Counter(r['pricing'] for r in orders.values()),'partial fabrication',cost)
