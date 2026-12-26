"""Check the offline result set only. No devices or service calls."""
from pathlib import Path
import sys,csv,math,collections
import cadquery as cq
root=Path(sys.argv[1])
tables={q.stem:list(csv.DictReader(q.open()))for q in root.glob('*.csv')}
assert len(tables)==27 and sum(map(len,tables.values()))==6098
for name,table in tables.items():
    for r in table:
        assert None not in r and None not in r.values(),(name,r)
        if name!='inputs':assert r['release']=='0'
def row(k,**criteria):
    a=[r for r in tables[k]if all(r[t]==str(v)for t,v in criteria.items())]
    assert len(a)==1,(k,criteria,len(a))
    return a[0]
def close(a,b,d=.00001):
    assert abs(float(a)-b)<d,(a,b)
for a in tables['application']:
    close(a['N40_Wh'],1152-float(a['pack_Wh']))
    close(a['adverse_base_margin'],.6*44.8*29.4-float(a['adverse_base_Wh']))
    if a['thermal_index']=='1' and a['path']=='target':
        ph=[x for x in tables['separate-phases']if x['case']==a['case'] and x['profile']==a['supply']]
        for key,dest in [('energy_Wh','pack_Wh'),('yaw_s','yaw_s'),('offloaded_input_Wh','OEM_extra_Wh')]:
            close(a[dest],sum(float(x[key])for x in ph))
        close(sum(float(x['seconds'])for x in ph)/60,469.3785587)
for a in tables['concurrency']:
    close(a['regulated_including_overhead'],float(a['target_V'])*float(a['stressed_A']))
    close(a['old_V'],41-.35*float(a['old_A']))
assert float(row('concurrency',index=1,arm_W=240,source='cpu')['target_V'])<40
a=row('mass',head='L22',pack='N40',account='distributed',extra_controller_kg=1,neck_extra_kg=.5,full_al_plate_kg=0.0)
close(a['combined_z'],309.9125599)
close(row('joints',task='pull',joint='E',palm_kg=.25,eta=.52,rad_s=.25)['fails'],37)
for n,i,h,margin in [('guarded',0,1932,103.59245),('scan_yaw',0,4680,63.88817),('scan_and_interaction',0,5892,45.96457),('scan_and_interaction',3,5892,-30.45851)]:
    a=row('yaw-hold',case=n,source='cpu',index=1,stationary_Arms=i)
    close(a['yaw_s'],h)
    close(a['N40_margin'],margin)
for k,conf in [('bay','clashes'),('service','service-conflicts'),('large-station','large-conflicts')]:
    hits=collections.Counter((q['item'],q['stage'])for q in tables[conf])
    for q in tables[k]:
        assert int(q['retained'])==1850
        assert hits[q['item'],q['stage']]==int(q['intersections'])
for k,st,n in [('N25','straight_service',57),('N30','straight_service',53),('N40','withdraw',57),('N40','withdraw_plus4',68)]:
    q=row('large-station'if k=='N40'else 'service',item=k,stage=st)
    close(q['intersections'],n)
    assert q['tray']==q['arm']=='0'
close(row('clashes',item='tall plug')['overlap_mm3'],3491.3147478)
for name,n in [('reservations',4),('service',5),('large',5)]:
    objs=cq.importers.importStep(str(root/(name+'.step'))).val().Solids()
    assert len(objs)==n,(name,len(objs))
    assert all(x.isValid()and x.Volume()>0 for x in objs)
delta=list(csv.DictReader((Path(__file__).parent/'delta.csv').open()))
assert len(delta)==17 and len({r['id']for r in delta})==17
for d in delta:
    assert d['canonical']=='EXCLUDED' and d['release']=='0' and None not in d
    if d['USD_unit']!='TBD':close(d['USD_extended'],float(d['quantity'])*float(d['USD_unit']))
print('27 result tables, 6098 rows, 14 gauge solids, 17 excluded deltas. No release.')
