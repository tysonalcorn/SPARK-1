"""Batch allowances for the assigned head rows only. Offline planning, USD and mm."""
import csv, hashlib, math, os, sys
from pathlib import Path

if not __debug__:
    raise RuntimeError('Keep assertions enabled')

def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))

here=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here.parents[4]
os.chdir(here)
assert hashlib.sha256((base/'cad/parts.csv').read_bytes()).hexdigest()=='a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50'
assert hashlib.sha256((base/'BOM.csv').read_bytes()).hexdigest()=='e4e2b4c2443b7e2591563097348b3f8d2cd4b88d04e4a97ec692130f59ad3a5c'
canon=read(base/'BOM.csv')
assign=[r for r in canon if r['system']=='Head' and r['scope']=='Vehicle' and r['make_buy'] in ('Print candidate','Fabricate') and r['cost_basis']=='TBD']
l8={r['line']:r for r in read(Path('../../l8/bom/C7B-installed.csv'))}
s30={r['id']:r for r in read(base/'cad/parts.csv')}
def get(row):
 key=row['line_id'][4:]
 if key=='N01': return ['U24_neck1','U24_neck-1']
 names=l8[key]['cad_ids'].split('|')
 if len(names)==1 and names[0] not in s30:names=[k for k in s30 if k.startswith(names[0])]
 return names
def dim(id):
 b=list(map(float,s30[id]['bounds_mm'].split()))
 return sorted([round(b[i+3]-b[i],4)for i in range(3)], reverse=True)

assert len(canon)==712 and len(assign)==120 and len({r["line_id"] for r in assign})==120
def emit(name,items):
    with Path(name+'.csv').open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(items)
def batch(key,d):
    if key=='N01':return 'F3'
    n=int(key[1:])
    if n in [18,19,97]:return 'FR4'
    if n==45:return 'PC'
    if n in [66,72]:return 'kit'
    if n in [99,100]:return 'loom'
    if n in [60,80,82,102,166]:return 'bond'
    if n in [48,51,54,58,59,63,68,95,96]:return 'optical'
    if n in [47,49,50]:return 'black'
    if n in [122,128,134]:return 'form'
    if n in [52,55,57,61,65,67,69,94,103,156,157,165,168,169]:return 'PETG'
    if n in [81,84,105,106,118,131,143,144,150]:return 'bar'
    if n in [117,127,129,135,139]:return 'lathe'
    if abs(d-7.85)<.1:return 'pins'
    if abs(d-2.70)<.02:return 'plate'
    return 'soft'

mapping=[]
bins={}
used=set()
for row in assign:
    key=row['line_id'][4:]
    ids=get(row)
    assert len(ids)==int(row['quantity'])==int(row['cad_records'])
    assert not (set(ids)&used)
    used.update(ids)
    v=sum(float(s30[i]['volume_mm3'])for i in ids)
    g=float(l8[key]['cad_g']) if key!='N01' else v*.00270
    group=batch(key,g/v*1000)
    bins.setdefault(group,[]).extend(ids)
    mapping.append(dict(line_id=row['line_id'],item=row['item'],quantity=row['quantity'],unit=row['unit'],
                        make_buy=row['make_buy'],batch=group,cad_ids='|'.join(ids),proxy_g=round(g,5),
                        model_mm3=round(v,4),charge='included in batch only',release=0))
assert set(used)<=s30.keys() and len(used)==241
emit('mapping',mapping)
# Conservative rectangular blanks. Reserve 2 mm on each edge for cuts and holding.
cuts=[]
def plate():
    x=y=h=0.
    lot=1
    for i in sorted(bins['plate'],key=lambda j:-dim(j)[0]):
        a,b,c=dim(i)
        assert b+4<=304.8 and c+.6<=12.7
        if x+b+4>304.8:
            y+=h
            x=h=0.
        if y+a+4>1219.2:
            lot+=1
            x=y=h=0.
        cuts.append(dict(batch='plate',stock=lot,id=i,x_mm=round(x,4),y_mm=round(y,4),
                         reserve_x=b+4,reserve_y=a+4,envelope_depth=c))
        x+=b+4
        h=max(h,a+4)
    return lot
def bar(group,limit,width,roundbar=False):
    offset=0
    lot=1
    for i in sorted(bins[group],key=lambda j:-dim(j)[0]):
        a,b,c=dim(i)
        if roundbar:
            # Cylindrical profiles use maximum diameter with known axial orientation.
            if i.startswith(('DV_pitch_broach','DV_yaw_broached','B2_locknut','B2_shim','DV_inner_spacer')):
                axis,d=c,a
            else:axis,d=a,b
            width_needed=d+1
        else:
            axis,width_needed=(c,a+4) if a+4<=width else (a,b+4)
        assert width_needed<=width,(group,i,dim(i),width_needed)
        if offset+axis+6>limit:
            lot+=1
            offset=0
        cuts.append(dict(batch=group,stock=lot,id=i,x_mm=0,y_mm=round(offset,4),
                         reserve_x=width_needed,reserve_y=axis+6,envelope_depth=c))
        offset+=axis+6
    return lot
lots={'plate':plate(),'bar':bar('bar',609.6,101.6),'pins':bar('pins',304.8,15.875,True),
      'lathe':bar('lathe',304.8,50.8,True),'F3':bar('F3',609.6,76.2)}
emit('blanks',cuts)
print('Net lots',lots,'occurrences',len(used))
for g in bins: print(g,len(bins[g]),' '.join(x['line_id'][5:] for x in mapping if x['batch']==g))

sources={r['line_id']:r for r in canon}
def price(id):
    r=sources[id]
    return float(r['unit_price']),r['evidence']
ht='https://www.onlinemetals.com/en/buy/alloy-steel/2-000-alloy-steel-round-bar-4140-cold-finished-heat-treated/pid/mp-00002444'
feed='https://us.store.bambulab.com/products/petg-hf?id=654943233990885389'
osh='https://docs.oshpark.com/services/two-layer/'
# USD, hours. Machine-only hourly assumptions exclude all labor.
# Group, material benchmark, unit, unit price, reference, prep labor h, first run machine h, yield, equipment USD/h, attendance, finishing labor h, gap
petg=sum(r['proxy_g']for r in mapping if r['batch']=='PETG')*1.25
lots['PETG']=math.ceil(petg/.85/1000)
lots.update({'PC':1,'FR4':1,'K10':1,'K05':0})
process=[
('plate','6061-T651 0.5 x 12 x 48 in','plate',747.23,'https://www.onlinemetals.com/en/buy/aluminum/0-5-aluminum-plate-6061-t651-domestic/pid/24273',
  12,18,.90,45,.7,6,'Thin plate warp, tooling and 120T tooth finishing TBD'),
('bar','6061-T6511 4 x 4 x 24 in SHOP-B1','bar',*price('SHOP-B1'),
  8,11,.90,45,.8,4,'Form cutters, bearing bores, web distortion TBD'),
('pins','4140 HT 0.625 x 12 in STR-04 price basis','bar',*price('STR-04'),
  4,5,.90,35,.9,3,'Gauge only. Formable grades for rivets, grinding and temper TBD'),
('lathe','4140 HT 2 x 12 in comparator','bar',89.97,ht,
  4,4,.90,35,1,1.75,'Spline broach, jaws, spindle thread and actual alloy TBD'),
('form','Steel sheet and formed hardware','TBD',0,'',
  2,1.5,.90,35,1,1,'Stock gauge, spring temper and forming tooling TBD'),
('F3','6061-T6511 1.5 x 3 x 24 in SHOP-B2','bar',*price('SHOP-B2'),
  2.5,3,.9,45,.8,1.25,'Baseline assumed alloy. Qualification, taps and inspection fixtures TBD'),
('PETG','PETG HF MSRP, pooled test color','1 kg',18.99,feed,
  4,petg/18,.85,1,.04,4,'No actual slice. Colors, coupon, supports and printer suitability TBD'),
('PC','Clear PC 12 x 48 x 1/8 in forming comparison','sheet',37.30,'https://www.homedepot.com/p/308668846',
  1.5,1,.75,15,1,1.25,'Forming stock only. Optical tooling, haze, impact and certification TBD'),
('FR4','Two distinct 1.6 mm two-layer prototypes only','two 3-copy lots',round(36*33/25.4**2*5,2)+round(23*17/25.4**2*5,2),osh,
  0,0,1,0,0,0,'B019 and B097 conditional targets. B018 1 mm TBD. No PCBA labor or placement'),
('optical','Opacity, films, diffusers and diaphragm','TBD',0,'',
  2,1,.85,15,1,2,'Materials, mold, optical process and finishing TBD'),
('black','Black baffle family','TBD',0,'',
  1,1,.85,15,1,.75,'Opaque material, coating and light leakage control TBD'),
('soft','Elastomer, insulation and liner cutting','TBD',0,'',
  2,1.5,.85,15,1,2,'Separate hardness, pitch, thickness, molding and stock TBD'),
('bond','Adhesive interfaces','included',0,'',
  0,0,1,0,0,0,'Process features only. Include in future joint qualification and assembly'),
('kit','Switch seal and servo horns','included',0,'',
  0,0,1,0,0,0,'Confirm kit contents before assigning additional cost'),
('loom','Touch braid and stub','included',0,'',
  0,0,1,0,0,0,'Carry only in harness quote. No separate labor or stock charge'),
('K10','4140 HT 2 x 24 in cost comparison only','bar',179.95,ht,
  3,5,.90,45,.9,2,'Exact certified 42CrMo4 +QT price TBD. No grade substitution'),
('K05','300 HV relief washer trial','pins remnant',0,price('STR-04')[1],
  1.5,.75,.90,35,1,.75,'Offcut proxy from pins. Heat treatment, grinding and hardness inspection TBD')]
out=[]
assert {r[0]for r in process}==set(bins)|{'K10','K05'}
for g,name,unit,usd,url,prep,h,y,rate,watch,finish,gap in process:
    hrs=h/y
    labor=prep+hrs*watch+finish/y
    n=lots.get(g,0)
    direct=round(labor*28.25,2)
    burden=round(.35*direct,2)
    equipment=round(hrs*rate,2)
    material=round(usd*n,2)
    scope='option' if g.startswith('K')else 'canonical'
    item=dict(batch=g,scope=scope,stock_basis=name,stock_count=n if n else 'TBD' if unit=='TBD' else 'shared',
        order_unit=unit,unit_USD=usd or 'TBD',priced_stock_USD=material,prep_h=prep,
        first_run_h=round(h,5),yield_assumed=y,equipment_h=round(hrs,5),equipment_rate=rate,
        attended_fraction=watch,finishing_first_h=finish,labor_h=round(labor,5),labor_USD=direct,
        labor_burden_USD=burden,equipment_USD=equipment,partial_USD=round(material+equipment+direct+burden,2),
        reference=url or 'TBD',gap=gap,release=0)
    out.append(item)
emit('batches',out)
summary=[]
for label,removed,added in [('canonical',set(),set()),('K10_change',{'F3'},{'K10','K05'}),
                            ('with_K10',{'F3'},{'K10','K05'})]:
    def include(k):
        if label=='K10_change':return int(k in added)-int(k in removed)
        return int(k in bins and k not in removed or k in added)
    vals={key:round(sum(r[key]*include(r['batch']) for r in out),2) for key in
        ('priced_stock_USD','equipment_h','labor_h','labor_USD','labor_burden_USD','equipment_USD','partial_USD')}
    summary.append(dict(scenario=label,**vals,unpriced_balance='TBD',release=0))
emit('summary',summary)
print(summary)
print('PETG gross g',petg/.85)
# Optional replacement is separate from the exact canonical mapping.
alternate=[]
for r in read(Path('../neck/BOM.csv')):
    if r['line_id'] not in ('L10-K01','L10-K05'):continue
    rail=r['line_id']=='L10-K01'
    group='K10' if rail else 'K05'
    names=[x['id'] for x in read(Path('../neck/register.csv') if rail else Path('../../l9/cad/register.csv'))
           if rail or x['id'].startswith('N9_shim_')]
    assert len(names)==int(r['quantity'])
    start=0 if rail else max(t['y_mm']+t['reserve_y']for t in cuts if t['batch']=='pins' and t['stock']==3)
    length=len(names)*(298 if rail else 7.6)
    assert start+length<=(609.6 if rail else 304.8)
    assert math.hypot(36+4,14.5+4)<45
    alternate.append(dict(line_id=r['line_id'],quantity=r['quantity'],unit=r['unit'],batch=group,cad_ids='|'.join(names),
                      prior_line=r['prior_line'] or 'L9-N05 if already included',stock='2 x 24 in equivalent' if rail else 'pins stock 3',
                      start_mm=start,reservation_mm=length,increment='replace F3' if rail else 'once only',release=0))
assert len(alternate)==2
emit('options',alternate)
for g in lots:
    pieces=[t for t in cuts if t['batch']==g]
    for i,t in enumerate(pieces):
        for u in pieces[:i]:
            if t['stock']!=u['stock']:continue
            assert any(a[k+'_mm']+a['reserve_'+k]<=b[k+'_mm']+1e-5 for a,b in ((t,u),(u,t))for k in ('x','y'))
assert abs(summary[0]['partial_USD']+summary[1]['partial_USD']-summary[2]['partial_USD'])<.001
