"""Audit the baseline and produce a no-double-count Head + Audio decision index."""
from reviewcost import read,emit,D
from decimal import Decimal as M
from collections import Counter
from pathlib import Path
import sys,hashlib,math
f=Path(sys.argv[1])
assert hashlib.sha256(f.read_bytes()).hexdigest()=='e4e2b4c2443b7e2591563097348b3f8d2cd4b88d04e4a97ec692130f59ad3a5c'
base={r['line_id']:r for r in read(f)if r['system'] in ('Head','Audio')}
assert len(base)==288
allcad={r['id']for r in read(f.parent/'cad/parts.csv')}
link={r['line_id']:r['cad_ids']for r in read(D.parent/'l9/bom/coverage.csv')if r['scope']=='S30'}
decisions={}
for file,count in [('costaudio/map.csv',30),('costmake/mapping.csv',120),('costbuy/map.csv',106),('review-map.csv',25)]:
    data=read(D/file)
    assert len(data)==count
    for row in data:
        k=row['line_id']
        assert k not in decisions
        b=base[k]
        assert (row['quantity'],row['unit'])==(b['quantity'],b['unit'])
        ids=link.get(k,'')
        if file.startswith('costaudio'):
            assert all(b[key]==row[key] for key in b)
            ids=row['cad_ids']
            cost=row['route']
            group='audio-'+cost
            ref=row['selection']
        elif file.startswith('costmake'):
            assert set(ids.split('|'))==set(row['cad_ids'].split('|')),k
            cost='Manufacturing allowance'
            group=row['batch']
            ref='costmake/batches.csv'
        elif file.startswith('costbuy'):
            cost=row['pricing_basis']
            group=row['bundle_id']
            ref=row['mpn']
        else:
            assert row['cad_id']==ids
            cost=row['kind']
            group=row['group']
            ref='review-groups.csv'if group else row['notes']
            group={'socket':'H-S30-B204','insert':'H-S30-B206','hex':'H-Hex'}.get(group,group)
        decisions[k]=(ids,cost,group,ref,file)
for k,b in base.items():
    if k not in decisions:
        assert b['system']=='Head'and b['scope']!='Vehicle'
        decisions[k]=(link[k],'Out of scope',b['scope'],b['part_reference'],'BOM.csv')
allids=[];index=[]
for k in sorted(decisions):
    ids,cost,group,ref,file=decisions[k]
    b=base[k]
    parts=ids.split('|')if ids else []
    assert len(parts)==int(b['cad_records']),(k,parts)
    allids.extend(parts)
    index.append(dict(**b,cad_ids=ids,comparison=cost,group_ref=group,description=ref,detail=file))
assert len(allids)==len(set(allids))==866 and set(allids)<=allcad
vehicle=[r for r in index if r['scope']=='Vehicle']
assert len(vehicle)==279 and sum(r['extended_price']=='TBD'for r in vehicle)==232
emit('order-index.csv',index)
bundles=read(D/'costbuy/bundles.csv')
assert len(bundles)==84
for r in bundles:
    if r['source_url'].startswith('../../l8/'):r['source_url']=r['source_url'][3:]
    if r['bundle_id']=='H-S30-B204':
        assert r['required_qty']=='2'and r['orders']=='2'
        r.update(required_qty=6,orders=6,order_usd='0.36',line_ids=r['line_ids']+'|S30-X06|S30-X07|S30-X08|S30-X09')
    if r['bundle_id']=='H-S30-B206':
        assert r['required_qty']=='4'and r['orders']=='1'
        r.update(required_qty=8,remaining=92,line_ids=r['line_ids']+'|S30-X10|S30-X11|S30-X12|S30-X13')
bundles.append(dict(bundle_id='H-Hex',line_ids='S30-X21|S30-X22',mpn='Bolt Depot 4783',required_qty=2,unit='ea',
                    pack_qty=1,orders=2,remaining=0,pack_price_usd='0.05',order_usd='0.10',source_url='https://boltdepot.com/Product-Details?product=4783'))
assert sum(M(str(r['order_usd']))for r in bundles if r['order_usd']!='TBD')==M('487.4029')
emit('head-offers.csv',bundles)
stock=read(D/'costmake/summary.csv')[0]
basepetg=sum(float(r['proxy_g'])for r in read(D/'costmake/mapping.csv')if r['batch']=='PETG')*1.25/.85
added=sum(float(r['volume_mm3'])for r in read(D/'review-map.csv')if r['kind']=='Print allowance')*.00127*1.25/.85
increment=math.ceil((basepetg+added)/1000)-math.ceil(basepetg/1000)
assert increment==1
charge=M(str(increment))*M('18.99')
extra_h=added/18
extra_labor=(40+8*12)/60
extra=M(str(round(extra_h+extra_labor*28.25*1.35,2)))
audio=[r for r in read(D/'costaudio/map.csv')if r['scope']=='Vehicle']
a=sum(M(r['plan_usd'])for r in audio)
head=M('487.4029')+M(stock['partial_USD'])+charge+extra
print('vehicle IDs',len(vehicle),'CAD records',sum(int(r['cad_records'])for r in vehicle))
print('PETG base and extra g',basepetg,added,'hours extra',extra_h,extra_labor,charge,extra)
print('partial USD Head',head,'Audio',a,'both',head+a)
print(Counter(r['comparison']for r in vehicle if r['extended_price']=='TBD'))

placements=read(D.parent/'l8/bom/placements.csv')
assert {r['installed_id']for r in placements}<=allcad and len({r['installed_id']for r in placements})==129
fees=[]
for board in ['D1','Privacy13']:
    refs=[r for r in placements if r['board']==board]
    contacts=sum({'WS2812B-2020-V6':4,'SN74HCS74PWR':14,'TLV803EA43DBZR':3,'TPS22918DBVR':6}.get(r['MPN'],2)for r in refs)
    for sides in [1,2]:
        fees.append(dict(board=board,line='E-PCBA',sides=sides,placements=len(refs),unique=len(set(x['MPN']for x in refs)),
                         joints=contacts,setup_USD=25.56*sides,stencil_USD=8.21*sides,
                         placement_USD=round(.0016*contacts,4),subtotal_USD=round(sides*33.77+.0016*contacts,4),
                         basis='Standard service sensitivity only',source='https://jlcpcb.com/help/article/pcb-assembly-price'))
assert [r['joints']for r in fees]==[340,340,47,47]
emit('service-sensitivity.csv',fees)
