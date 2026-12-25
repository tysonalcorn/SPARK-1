# SPDX-License-Identifier: MIT
"""Read the parked public register. Generate estimates in a new directory only."""
from pathlib import Path
import argparse
from collections import Counter,defaultdict
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from math import ceil
import re

args=argparse.ArgumentParser()
args.add_argument('root',type=Path,help='Repository root')
args.add_argument('out',type=Path,help='New output folder')
arg=args.parse_args()
if not __debug__:
    raise RuntimeError("Assertions required")
pins={'BOM.csv':'e4e2b4c2443b7e2591563097348b3f8d2cd4b88d04e4a97ec692130f59ad3a5c',
      'validation/bom-occurrences.csv':'c83707993f2e6523c518047de1bd465e1e56a8b14685866475ef0cd63197ef1c',
      'cad/parts.csv':'a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50',
      'print/index.csv':'66785695716d1050e89a5ece0ca963e1045f2d80d574aa72b736d83d1e82d1ca'}

def read(f):
    p=arg.root/f
    assert sha256(p.read_bytes()).hexdigest()==pins[f],f
    with p.open(encoding='utf-8',newline='')as s:
        return list(csv.DictReader(s))

def write(f,rows):
    with (arg.out/f).open('w',encoding='utf-8',newline='')as s:
        w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def money(x):
    return D(str(x)).quantize(D('.01'),rounding=ROUND_HALF_UP)

all_lines=read('BOM.csv')
lookup={r['line_id']:r for r in all_lines}
v={k:r for k,r in lookup.items() if r['scope']=='Vehicle'}
m=read('validation/bom-occurrences.csv')
cad=read('cad/parts.csv')
pr=read('print/index.csv')
owner={r['cad_id']:r['line_id'] for r in m}
assert len(v)==591 and len(owner)==len(m)==2033
assert len(pr)==62 and len({r['id'] for r in pr})==62
mesh=defaultdict(list)
counts=Counter(owner.values())
for x,r in zip(cad,m,strict=True):
    assert x['id']==r['cad_id'] and x['position']==r['position']
for r in pr:
    assert r['qty']=='1' and r['material']=='PETG Pro'
    assert r['member']==m[int(r['position'])-1]['mesh_member']
    mesh[owner[r['id']]].append(r)
assert len(mesh)==58 and all(len(rs)==int(v[k]['quantity'])==counts[k] for k,rs in mesh.items())
assert sum(r['extended_price']=='TBD' for r in v.values())==508
assert sum(D(r['extended_price']) for r in v.values() if r['currency']=='USD')==D('5662.6629')
arg.out.mkdir(parents=True,exist_ok=False)

# Material is charged once per distinct color, never per mesh.
feed={r['item'].split(', ')[-1]:r['line_id'] for r in all_lines if r['scope']=='Feed reference'}
url='https://store.inslogic3d.com/products/petg-pro-filament'
spools=[]
for color,k in sorted(feed.items()):
    group=[r for r in pr if r['color']==color]
    g=sum(D(r['historic_feed_g'])for r in group)
    seconds=sum(D(r['historic_seconds'])for r in group)
    assert g==D(lookup[k]['quantity'])
    for yield_pct in [95,90,80]:
        n=ceil(g/(yield_pct*10))
        hours=seconds/D(3600)*100/yield_pct
        spools.append(dict(feed_id=k,color=color,meshes=len(group),feed_g=g,
            historic_h=round(seconds/3600,5),yield_pct=yield_pct,
            usable_g_per_kg=yield_pct*10,new_1kg_spools=n,compare_USD_per_spool='21.99',
            material_USD=money(n*D('21.99')),machine_h=round(hours,5),
            energy_USD=money(hours*D('.18')*D('.16')),
            hands_on_h=round(D(len(group))*D(8)/60,4),
            observation='2026-12-25 US comparison only',source=url))
write('print-cost.csv',spools)

# Small-lot operation allowances, stock separate. Times in minutes.
jobs=[]
def job(k,operation,setup,cut,check):
    r=v[k]
    n=int(r['quantity'])
    assert counts[k]==n
    total=setup+n*(cut+check)
    jobs.append(dict(line_id=k,item=r['item'],pcs=n,operation=operation,
        setup_min=setup,work_min_each=cut,inspection_min_each=check,
        total_min=total,low_75_USD=money(D(total)*75/60),
        mid_100_USD=money(D(total)*100/60),high_150_USD=money(D(total)*150/60)))
job('STR-03','Four uprights from plate. Mill profiles slots pilots and cross holes',180,120,25)
job('STR-04','Turn barrels and cross drill threads',60,20,5)
job('FR-012','Mill deck pockets and bores with two face setups',120,150,30)
for j in range(4,8):
    k=f'FR-{j:03d}'
    if j<7:
        job(k,'Cut profile and deburr',10,4,2)
    else:
        job(k,'Cut deburr and drill rib pin bores',25,12,6)
write('operation-cost.csv',jobs)
# Geometry-only comparison for sharing raw stock.
layout=[]
def blank(k,num,x,y,z,a,b,c,l,w,h):
    assert x+a<=l-5 and y+b<=w-5 and z+c<=h and min(x,y)>=5
    for t in layout:
        assert x>=t['x']+t['dx']+3 or t['x']>=x+a+3 or y>=t['y']+t['dy']+3 or t['y']>=y+b+3
    layout.append(dict(line_id=k,piece=num,x=x,y=y,z=z,dx=a,dy=b,dz=c,unit='mm',
        material_reference='STR-03',status='Nested concept only'))
size=[914.4,304.8,25.4]
y=5
for i,b in enumerate([24,24,44,44],1):
    blank('STR-03',i,5,y,0,667,b,24,*size)
    y+=b+3
blank('FR-012',1,675,5,0,224,274,20,*size)
write('plate-layout.csv',layout)
assert 12*3+10+1944<=2000 and (19.6+2+3)*6+10<304.8

# Only dimensional candidates. No cross-compatibility inferred.
possible={'S30-B185':'ME-14','S30-B192':'ME-22','S30-B193':'ME-19'}
packs=[]
for k,r in v.items():
    if not (r['quantity'].isdigit() and r['pieces_per_order_unit'].isdigit() and
            int(r['pieces_per_order_unit'])>1 and r['unit']!='mm'):
        continue
    n=int(r['order_count'])*int(r['pieces_per_order_unit'])
    demand=int(r['quantity'])
    more=[x for x,y in possible.items() if y==k]
    extra=sum(int(v[x]['quantity']) for x in more)
    assert n>=demand+extra
    packs.append(dict(line_id=k,installed=demand,stock_pieces=n,unused=n-demand,
        potential_same_size=' '.join(more),additional_if_matched=extra,
        stock_left_if_matched=n-demand-extra,status='No substitution credit'))
write('pack-balance.csv',packs)

jobs_by_id={r['line_id']:r for r in jobs}
def route(k,r):
    if r['extended_price']!='TBD':
        if k in ('STR-03','STR-04','ME-ST01','ME-ST02'):
            return 'Stock or supplier cut',k,'Raw material or supplier cut only. Finish work separate.'
        if k in ('S-C24F_14122_R546','S-C24S_14122_R657','ME-ST03'):
            return 'Catalog or pack','14122','Consolidate 30 + 4 + 4 pieces. Exclude FR-015 and FR-068.'
        return 'Catalog or pack',k,'Retain existing price once. Verify grade, fit and included kit parts.'
    if k in mesh:
        return 'Print pool',' '.join(sorted({feed[x['color']]for x in mesh[k]})),'One feed pool across all meshes. No extra fabricated purchase.'
    if k=='SKIN-02':
        return 'Scope control','print-cost.csv','Feed pool owner. Coupons and finish still open.'
    if k in ('SHOP-01','CARRIAGE'):
        return 'Scope control','operation-cost.csv' if k=='SHOP-01' else 'TBD','Do not add an umbrella amount over itemized work.'
    if k in jobs_by_id:
        if k=='FR-012':
            return 'Conditional co-nest','STR-03','One possible shared plate. Material, nesting and process unconfirmed.'
        return 'Stock covered','ME-ST01','Existing 2 m stock. See operation allowance for secondary cutting.'
    if k in possible:
        return 'Conditional pack reuse',possible[k],'Dimension match only. Verify head, class, material, grip and thread before reuse.'
    if k in ('S30-B173','S30-B178'):
        return 'Joint quote','S30-B173 S30-B178','Compare one M3 x 10 DIN 912 lot for eight. Verify geometry and retention.'
    if k in ('S30-B219','S30-B220'):
        return 'Kit scope open','TBD','Confirm supplied kit contents before separate purchase.'
    if k in ('S30-B018','S30-B019','E-PCBA','S30-B097'):
        return 'PCB scope',k,'Bare boards separate from placements. E-PCBA assembly only covers B018 and B019.'
    if k in ('ME-01','E-HAND','STOW','CLOCK','E-H-PROT','E-H-TAIL','E-Y2'):
        return 'Functional hold','TBD','Define hardware first. No price per graphic or clearance volume.'
    if k in ('FR-015','FR-068','FR-046'):
        return 'Interface hold','TBD','Supplier or geometric mismatch. No purchase or naming by appearance.'
    if k.startswith(('S-B24_PP45','S-B24_SB50')):
        return 'Connector scope','PWR-01 PWR-05','Confirm factory harness, mating contacts and guards. Never charge each shape.'
    if r['make_buy']=='Buy / fabricate':
        return 'Package quote',k,'Require itemized wiring or assembly quote, net of separately priced components.'
    if r['make_buy']=='Buy':
        return 'Purchase review',k,'Resolve model, qualified source, pack size and quote.'
    if r['make_buy']=='Fabricate':
        return 'Head manufacture',k,'Review material and operations as a family. Drawing or buy alternative needed.'
    if k in ('ME-03','ME-06','ME-08') or re.fullmatch('ME-(2[3-9]|30|31)',k):
        return 'Custom manufacture',k,'Compare machining by assembly. Confirm material, tolerances and qualification.'
    if k.startswith('FR-') and not re.search(r'nut|fastener|bolt|washer|pin',r['item'],re.I):
        return 'Custom manufacture',k,'Select a section and process before estimating blanks or time.'
    if re.search(r'\bM\d|_M\d|nut|fastener|bolt|washer|screw|insert|keeper|captive',r['item'],re.I):
        return 'Hardware definition',k,'Confirm purchased size or captive assembly. No source or stock allocation assumed.'
    return 'Detail review',k,'Group with its module. Confirm material, process and integration before costing.'
out=[]
for k,r in v.items():
    assert int(r['cad_records'])==counts[k]
    kind,ref,comment=route(k,r)
    num=int(r['quantity'])if r['quantity'].isdigit()else None
    if num is not None and counts[k]>num:
        shape='Grouped geometry'
    elif counts[k]==0:
        shape='No owned CAD'
    elif num and counts[k]==num:
        shape='Matched count'
    else:
        shape='Cross-check'
    out.append(dict(line_id=k,system=r['system'],item=r['item'],make_buy=r['make_buy'],
        installed=r['quantity'],unit=r['unit'],cad_records=counts[k],ownership=shape,
        mesh_records=len(mesh.get(k,[])),route=kind,reference=ref,
        existing_extension=r['extended_price'],currency=r['currency'],action=comment))
write('disposition.csv',out)
summary=[]
for label in sorted(set(r['route']for r in out)):
    group=[r for r in out if r['route']==label]
    summary.append(dict(route=label,vehicle_lines=len(group),
        unpriced=sum(r['existing_extension']=='TBD' for r in group),
        cad_records=sum(r['cad_records']for r in group),
        print_records=sum(r['mesh_records']for r in group)))
assert sum(r['vehicle_lines']for r in summary)==591
excluded=[dict(line_id=k,scope=r['scope'],item=r['item'],cad_records=counts[k],
               status='Excluded from Vehicle subtotal') for k,r in lookup.items() if k not in v and counts[k]]
assert len(excluded)==21
write('excluded.csv',excluded)
assert sum(r['cad_records']for r in summary)==1931
assert sum(r['cad_records']for r in excluded)==102
assert sum(r['print_records']for r in summary)==62
write('route-counts.csv',summary)
print('Parked vehicle rows 591. Unpriced 508. CAD records 2033. Meshes 62. Print families 58.')
for y in (95,90,80):
    g=[r for r in spools if r['yield_pct']==y]
    print(y,[sum(r[key]for r in g)for key in ('new_1kg_spools','material_USD','machine_h','energy_USD')])
print('Machining',[sum(r[key]for r in jobs)for key in ('total_min','low_75_USD','mid_100_USD','high_150_USD')])
# Verify registered order and blank dimensions independently of names.
spans=defaultdict(list)
for record in cad:
    b=[D(x)for x in record['bounds_mm'].split()]
    spans[owner[record['id']]].append(tuple(sorted(round(b[j+3]-b[j],3)for j in range(3))))
assert Counter(spans['STR-03'])=={(20,20,663):2,(20,40,663):2}
assert Counter(spans['STR-04'])=={(15,15,D('19.6')):6}
assert spans['FR-012']==[(16,220,270)]
assert Counter(x for j in range(4,8)for x in spans[f'FR-{j:03d}'])=={(20,20,84):3,(20,20,104):3,(20,20,230):6}
assert Counter(r['make_buy'] for r in out if r['mesh_records'])=={'Print candidate':38,'Fabricate':9,'Review':11}
assert sum(D(r['historic_feed_g'])for r in pr)==D('5736.6149')
assert len([r for r in out if r['ownership']=='Grouped geometry'])==17

def family(k,s):
    if k.startswith('S30-B'):
        i=int(k[5:])
        if 45<=i<=71:return 'Eye cheek and privacy optics'
        if 72<=i<=86:return 'Eye mechanism'
        if 87<=i<=104:return 'Head electronics mount and halo'
        if 105<=i<=127:return 'Stay crown and pitch'
        if 128<=i<=155:return 'Yaw drive and rotary retention'
        if 156<=i<=170:return 'Head duct and outer enclosure'
    if k.startswith('FR-'):
        return 'Structural frame and tabs'if int(k[3:])<48 else 'Tray and cable stow'
    if k.startswith('S30-X'):return 'Legacy head envelope check'
    for prefix,desc in [('S-P9','Wheel cover retention'),('S-W9','Wheel pod detail'),('S-T9','Captive shell attachment'),
                        ('S-S9','Bumper and nose'),('S-D14','Sensor surround'),('S-B24','Battery compartment'),
                        ('S-E25','Power mounting'),('S-AD','Audio compartment'),('S-C24','Compute bay')]:
        if k.startswith(prefix):return desc
    return s

groups=defaultdict(list)
for x in out:
    if x['existing_extension']=='TBD':
        groups[family(x['line_id'],x['system']),x['route']].append(x)
work=[]
for (a,b),items in sorted(groups.items()):
    known=all(x['unit'] in ('each','ea')and x['installed'].isdigit()for x in items)
    work.append(dict(family=a,route=b,lines=len(items),cad_records=sum(x['cad_records']for x in items),
                     piece_positions=sum(int(x['installed'])for x in items)if known else 'see units',
                     line_ids=' '.join(x['line_id']for x in items)))
assert sum(x['lines']for x in work)==508
write('families.csv',work)

