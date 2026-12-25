"""Construct excluded design comparisons only. Reads the public rollup."""
import csv
import sys
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
import hashlib
parent=Path(sys.argv[1])
dest=Path(sys.argv[2])
dest.mkdir(exist_ok=True,parents=True)
here=Path(__file__).resolve().parent
def read(p):return list(csv.DictReader(p.read_text().splitlines()))
def save(name,rows):
    with (dest/(name+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def cost(v):return str(D(v).quantize(D('.01'),rounding=ROUND_HALF_UP))
def stamp(path,expected):
    raw=(parent/path).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==expected,path
stamp('BOM.csv','92ea848cbd4d8464ce2bd973e6a8cdd2a5b34e08')
stamp('procurement/orders.csv','0db01e3601621ec9c6cce07515be8310112134d7')
bom=read(parent/'BOM.csv')
old={r['line_id']:r for r in bom}
assert len(old)==712 and old['PWR-01']['quantity']=='1'and old['ME-ST01']['quantity']=='1944'
assert len(read(parent/'procurement/orders.csv'))==193
hardware=read(here/'results/hardware.csv')
caps={r['sku']:r for r in read(here/'caps.csv')}
assert not set(x for x in old if x.startswith('G36-'))
items=[]
mark=[]
def add(code,name,scope,count,tag,note,part=None):
    k='G36-'+code
    ids=[r['id']for r in hardware if (('_M4_'in r['id'])if tag=='M4'else(r['id'].startswith(tag)and '_M4_'not in r['id'] and ('_M8_'not in r['id'] or tag.endswith('_M8_'))))] if tag else []
    if tag: assert len(ids)==count,(tag,ids)
    note += ' No order or installation.'
    row=dict.fromkeys(bom[0],'TBD')
    row.update(line_id=k,system='Power',item=name,part_reference=tag or name,quantity=count,unit='ea',
        make_buy='Fabricate'if tag else 'Review',status='G36 inert comparison',
        basis_or_open_issue=note,evidence='studies/g36/results/hardware.csv'if tag else 'studies/g36/README.md',
        currency='',scope=scope,cad_records=0,prior_line='NEW',cost_disposition='EXCLUDED',
        procurement_id=k,price_action='hold_separate',cost_reason='Isolated alternative or external shop only.',related_lines='')
    if part:
        z=caps[part]
        assert count==int(z['required_ea'])
        row.update(make_buy='Buy',part_reference='Bolt Depot '+part+' DIN 912 12.9 black oxide',unit_price=z['unit_USD'],
            currency='USD',extended_price=cost(D(z['unit_USD'])*count),evidence=z['source_URL'],cost_basis='Candidate',
            reference_date=z['source_day']+' catalog snapshot',order_count=count,order_unit='ea',pieces_per_order_unit=1)
    for i in ids:mark.append(dict(id=i,excluded_line=k))
    items.append(row)
a,b='Alternative','Fixture'
add('R','Revised runner L and R',a,2,'runner_','Replaces both studied runners. Two tapped holes per side.')
add('H','Heel support',a,2,'heel_','Pad pair only. Fit with M4 screws.')
add('K','Metal guide arch with key locations',a,2,'arch_','Replaces G35-A. No duplicate blank.')
add('L','Relieved slide liner',a,2,'liner_','Replaces G35-G. Sliding material and key wear open.')
add('4','M4 x 12',a,8,'M4','Four heel screws and four independent liner pins. Tip and locking proof required.','6507')
add('D','Central table blade',b,1,'bed_A','Replaces G35-W1. Carry over G35-W2 to W5 only for the fork gauge.')
add('C','Side capture left and right',b,2,'cage_','Independent service station C tracks. Anchors required.')
add('6','M6 x 30',b,8,'bed_M6_','Blade to first bench boundary.','6542')
add('8','M8 x 40',b,4,'cage_M8_','Partial thread. Confirm shank and runout with 24 mm grip.','6565')
add('P','M8 x 30',b,2,'lock_M8_','Captive-at-rest stop gauges. Positive anti-loosening open.','6563')
add('B','Independent datum interfaces',b,3,'datum_','One central and two side support abstractions. Not duplicate stock.')
add('S','Station restraint system',b,1,'','Independent foundations and chassis immobilizer. System definition pending.')
add('T','Guarded transfer and recovery equipment',b,1,'','Positive draw control and anti-runback plus secondary fall restraint. Scope open.')
assert sorted(r['id']for r in mark)==sorted(r['id']for r in hardware)
save('increment',items)
save('station-map',mark)
ops=[]
for line,n,setup,run,check,rate,blank in [
    ('new heel pads',2,24,12,10,115,[34,22,12]),
    ('runner holes',2,20,8,12,115,None),
    ('arch and liner features',4,32,12,22,115,None),
    ('steel table blade',1,40,60,25,140,None),
    ('cage pair from billet',2,120,150,50,140,[500,72,120])]:
    t=setup+n*run+check
    lab=rate*D(t)/60
    gross=n*blank[0]*blank[1]*blank[2]/1000 if blank else 0
    proxy=D('420.98')*D(str(gross))/(288*D('2.54')**3)
    ops.append(dict(comparison=line,n=n,setup_min=setup,cycle_each_min=run,inspection_min=check,rate_USD_hr=rate,
             labor_USD=cost(lab),oversize_mm='x'.join(map(str,blank))if blank else 'TBD or prior blank',
             gross_cm3=gross if blank else '',metal_proxy_USD=cost(proxy)if blank else 'TBD or prior blank',
             allowance_only='yes',release=0))
save('allowance',ops)
