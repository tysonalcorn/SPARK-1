"""Generate one explicitly partitioned ledger. Never combine the B and U columns."""
import csv,hashlib,zipfile
from decimal import Decimal as dec
from pathlib import Path
R=Path('../s39/results')
D=Path('results')
def read(f):
    with open(f) as io:return list(csv.DictReader(io))
out=[]
def add(scope,kind,key,link,qty,unit,value,notes,source='',digest=''):
    out.append(dict(scope=scope,type=kind,id=key,lot=link,qty=qty,unit=unit,reference_USD=value,detail=notes,basis=source,sha256=digest,release=0))
def test(t,groups,n,basis):
    for s,w in groups.items():
        a=[x for x in t if x['stage']==s]
        assert len(a)==w[0] and sum(int(r['hits'])>0 for r in a)==w[1],(s,len(a))
    assert sum(int(x['hits']) for x in t)==n,basis
m=read('../s39-kit/manifest.csv')
j={r['id']:r for r in m if r['kind']=='OCCURRENCE'}
for r in m:
    if r['kind']=='FILE':
        assert hashlib.sha256((Path('../..')/r['path']).read_bytes()).hexdigest()==r['sha256']
lot={r['lot']:r for r in read(R/'lots.csv')}
blank={r['stock_mpn']:r for r in read(R/'stock.csv')}
for r in m:
    k,id=r['kind'],r['id']
    if k not in ('LOT','BLANK','CUT','PLATE','SCENARIO'): continue
    if k=='PLATE'and r['disposition']=='excluded alternate':continue
    url=r['path']
    if k=='PLATE':
        a=zipfile.ZipFile(Path('../..')/url)
        nm=r['notes'].split(' /')[0]
        assert any(hashlib.sha256(a.read(n)).hexdigest()==r['sha256']for n in a.namelist()if n.endswith(nm))
    if k=='LOT':url=lot[id]['basis'].replace('results/','studies/s39/results/')
    if k=='BLANK':url=blank[id]['url']
    val=r['add_USD_ref'] or ('43.98' if k=='SCENARIO' else 'TBD' if k=='LOT' else '')
    add('PETG' if k in ('SCENARIO','PLATE')else 'U',k,id,r['parent'],r['qty'],r['unit'],val,r['notes'],url,r['sha256'])
u={
'A0':(1,'400 square ×12.7 host patch, 4 holes Ø10.5, no substrate',''),
'A1':(4,'M10×50 ISO coarse 8.8 hex BR10X50FCLZ','https://belmetric.com/content/A-PDF_Drawings/BR10X50FCLZ.pdf'),
'A2':(8,'M10 hardened plain washer WFHV10CLZ, one each side','https://belmetric.com/content/A-PDF_Drawings/WFHV10CLZ.pdf'),
'A3':(4,'M10 prevailing hex, grade 10, height 11.5 proxy HNHN-M10-C10-Z','https://accu-components.com/us/high-nylon-locking-nuts/495564-HNHN-M10-C10-Z')}
for k,(n,text,url) in u.items():add('U','LOT',k,'',n,'each','TBD',text,url)
for k,n,u,d,pr in [('R1',2100,'mm','One 2100 stock. 657 ×2, 230 ×3, kerf 3 ×5, 81 offcut','27.51'),('R2',6,'each','14060 angle envelopes','7.86'),('R3',12,'set','One M5×8 plus one slide nut each','10.80'),('CUT',1,'cut','Supplier cut per stock length','3.00')]:
    add('B','LOT',k,'',n,u,pr,d,lot.get(k,lot['R1'])['basis'])
fixture={
'bed':(4,'380 × 19.05 × 12.7 rails, two primary and two separate catches'),
'end':(2,'380 × 19.05 × 38.1 opposed end stops'),
'cap':(8,'60 × 19.05 × 6.35 bridges'),
'shoe_P':(8,'22.225 × 15.875 × 19.05 spacers'),
'shoe_S':(8,'25.4 × 15.875 × 19.05 spacers'),
'bolt':(16,'M6 ×60 hex across flats 10 height 4, thread start TBD'),
'over':(16,'M6 upper washer Ø6.4 ×12 ×1.6'),
'under':(16,'M6 lower washer Ø6.4 ×12 ×1.6'),
'nut':(16,'M6 hex 10 AF ×6, locking unresolved')}
for k,(n,text) in fixture.items():add('B','LOT',k,'',n,'each','TBD',text,'results/bed.csv')
for route,model,n in [('U','tower',348),('B','bed',129)]:
    rows=read(D/(model+'.csv'))
    assert len(rows)==n and len(set(x['id'] for x in rows))==n
    for i,q in enumerate(rows):
        k=q['id']
        if k in j:
            key=j[k]['parent']
        elif route=='U':
            key={'interface':'A0','bolt':'A1','nut':'A3','top':'A2','bottom':'A2'}[k.split('_')[-1]]
        else:key=next(t for t in fixture if k.startswith(t))
        assert any(x['scope']==route and x['id']==key and x['type']=='LOT' for x in out),k
        add(route,'CAD',k,key,1,'solid','',f"{model} {i+1} / {q['group']} / {q['bounds']}",f'results/{model}.csv')
    for r in out:
        if r['type']!='LOT' or r['scope']!=route or r['id']=='CUT':continue
        k=r['id']
        demand=(5 if route=='B' else 18) if k=='R1' else int(r['qty'])*(2 if k=='R3'else 1)
        assert sum(q['type']=='CAD'and q['scope']==route and q['lot']==k for q in out)==demand,(k,demand)
for scope,s in [('U','576.33'),('B','49.17'),('PETG','43.98')]:
    assert sum(dec(r['reference_USD']) for r in out if r['scope']==scope and r['reference_USD']not in ('','TBD'))==dec(s)
for route,desc in [('B','Independent rated primary and catch foundations, 12 holes total, containment for loose parts, restraint during loading and handling'),('U','Anchored substrate and independent catch, loose assembly support, post thread and load approval'),('U','Actual head or arm, motion hardware, power and sensors excluded'),('B','No table, upright, shell, head, arm, dummy or attached wiring allowed')]:
    add(route,'HOLD',desc,'','TBD','excluded','TBD','No credited capacity or inclusion')
assert len([r for r in out if r['type']=='PLATE'])==13
for name,n in [('tower-seat',60378),('bed-seat',8256)]:
    data=read(D/(name+'.csv'));test(data,{},0,name)
    assert sum(int(r['candidates']) for r in data)==n
assert sum(int(x['hits']) for x in read(D/'peer-cross.csv'))==54
assert all(r['valid']=='1' for r in read(D/'exchange.csv')) and len(read(D/'exchange.csv'))==478
assert len(read(D/'bed-access.csv'))==95 and all(r['hits']=='0' for r in read(D/'bed-access.csv'))
assert sum(int(r['hits'])for r in read(D/'floor-access.csv'))==12
assert sum(int(r['hits'])for r in read(D/'all-tabs.csv')if '0.05 / 0.5' in r['stage'])==16
with open('inventory.csv','w') as io:
    w=csv.DictWriter(io,list(out[0]),lineterminator='\n');w.writeheader();w.writerows(out)
print(len(out),'ledger entries. U 348, B 129, 13 jobs, 478 STEP records. Digital review only.')
