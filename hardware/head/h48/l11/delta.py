"""Prepare candidate rows and ownership map without editing the canonical register."""
from pathlib import Path
from collections import Counter
import csv,hashlib,sys
from decimal import Decimal
D=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve()
def get(f):return list(csv.DictReader(f.open()))
def out(path,items):
    with (D/path).open('w',newline='')as fp:
        w=csv.DictWriter(fp,fieldnames=list(items[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(items)
for file,digest in [('BOM.csv','5f50574148171629cc54b30f80777dc9c4de240417d5c4955c954813700c8107'),
                    ('procurement/orders.csv','dd6ac40b3adf6be0aa82cfc37b8086a716e99d420e183e05d6c0d3387874868c'),
                    ('procurement/requirements.csv','29adeb91cccf24fe77dfb1c83ac7a69003810b86fa587ac21919c6146361bb75')]:
    assert hashlib.sha256((base/file).read_bytes()).hexdigest()==digest
bom=get(base/'BOM.csv')
orders=get(base/'procurement/orders.csv')
assert len(bom)==712 and len(orders)==193
by={r['line_id']:r for r in bom}
groups={r['order_id']:r for r in orders}
study={r['line_id']:r for r in get(D.parent/'l10/order-index.csv')}
ha=[r for r in bom if r['system']in ('Head','Audio')and r['scope']=='Vehicle']
assert len(ha)==279 and set(study)=={r['line_id']for r in bom if r['system']in ('Head','Audio')}
assert all(all(study[k][field]==val for field,val in list(by[k].items())[:21])for k in study)
owner=[]
for r in ha:
    h=study[r['line_id']]
    oid=r['procurement_id']
    owner.append(dict(line=r['line_id'],system=r['system'],canonical_class=r['cost_disposition'],canonical_group=oid,
                      register_owner=groups.get(oid,{}).get('pricing',''),study_group=h['group_ref'],
                      action='reconcile_existing',cad_records=r['cad_records']))
out('home/overlap.csv',owner)
for sysid in ['SENS-06','SENS-07']:
    assert by[sysid]['cost_disposition']=='OPEN_FUNCTION'and sysid not in groups
reg=get(D/'results/register.csv')
counts=Counter(r['group']for r in reg)
assert counts==dict(M2=30,M3a=10,M3b=8,M3c=8,support=9,edit=7,**{'3415':14,'3692':16})
items=[]
purchase={}
def row(group,key,desc,part,quantity,cost,url,note,prior='',scope='Vehicle'):
    incremental=key not in by
    rate=cost is not None
    if group:purchase[group]=key
    row=[key,'Survey',desc,part,quantity,'ea'if group else 'set','Buy'if rate else 'Fabricate'if group else 'Review',
         'Hold',note,url,'USD'if rate else '',cost if rate else 'TBD',
         str(quantity*Decimal(cost))if rate else 'TBD','2026-12-25'if rate else 'TBD',scope,
         'LIST'if rate else 'TBD',quantity if rate else 'TBD','ea'if rate else 'TBD',1 if rate else 'TBD',counts.get(group,0),prior,
         'EXCLUDED'if scope!='Vehicle'else 'HOLD',key,'add_candidate'if incremental else 'replace_candidate',
         'Comparison only. Reconcile quantity and kit contents before assigning cost.',prior]
    assert len(row)==len(bom[0])
    items.append(dict(zip(bom[0],row)))
for part,key,desc,n,cost in [('3415','SENS-06','Short range front and flank stations',7,'21.11'),('3692','SENS-07','Caster approach stations',8,'12.83')]:
    assert counts[part]==2*n
    row(part,key,desc,'Pololu '+part,n,cost,'https://www.pololu.com/product/'+part,
        'Five-unit tier. Two CAD records per board. Sampled geometry only. Independent protection open. Retain unresolved rear coverage.'if part=='3415'else
        'Five-unit tier. Two CAD records per board. Supersedes separate historical comparison only if selected. No safety credit.',
        'SENS-02' if part=='3415' else 'E-DOWN')
for g,key,k,cost,label in [('M2','L11-03','6363','0.10','M2 x 6'),('M3a','L11-04','6379','0.06','M3 x 8'),
                           ('M3b','L11-05','6382','0.06','M3 x 16'),('M3c','L11-06','4773','0.07','M3 DIN 934 nut')]:
    row(g,key,label,'Bolt Depot '+k,counts[g],cost,'https://boltdepot.com/Product-Details?product='+k,
        'Increment only. A2 cost comparison. Confirm retention, heads, threads, grips and locking. Reconcile packs with existing demand.')
row('support','L11-07','Sensor mounting pieces','PA12 study',9,None,'hardware/head/h48/l11/results/register.csv',
    'One front, four side, four floor. Finish, inserts, tight drilling, electrical isolation, seals and inspection excluded.')
row(None,'L11-08','Ranging electronics and service loop','Four isolated segments plus 15 drops',1,None,'hardware/head/h48/l11/methods.md',
    'Specify electronics with EE. Branch protection, bus buffers, level translation, sensor resets, timing, leads and disconnects. Reuse shared infrastructure only by review.')
row(None,'L11-09','Tray height check','Separate 106 x 78 x 40 internal gauge',1,None,'hardware/head/h48/l11/results/cap.zip',
    'Temporary inspection tool only. One CAD record. No travel with vehicle.',scope='Fixture')
items[-1]['cad_records']=1
out('delta.csv',items)
owners=[]
for r in reg:
    name=r['replaces']
    if name:
        parent='L10-SN18'if name=='Front'else 'S-P9_L_rail'if name.startswith('P9_')else 'S-'+name
        assert parent=='L10-SN18'or parent in by
        status='replace_geometry_requote'
    else:
        parent=purchase[r['group']]
        status='bundled' if r['id'].endswith('_tof')else 'occurrence'
    owners.append(dict(id=r['id'],owner=parent,action=status,old_geometry=name,
                       baseline_group=by.get(parent,{}).get('procurement_id','')))
out('results/ownership.csv',owners)
print('Prior scope',Counter(x['canonical_class']for x in owner))
print('Partial comparison only',sum(Decimal(x['extended_price'])for x in items if x['currency']=='USD'))
