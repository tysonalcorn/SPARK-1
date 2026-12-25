"""Generate mutually exclusive head studies and the common body references in the public BOM schema."""
import csv,sys,hashlib
from pathlib import Path
from decimal import Decimal as D
from collections import Counter
here=Path(__file__).resolve().parent
root=here.parents[4]
l8=here.parents[1]/'l8'
dest=Path(sys.argv[1])
dest.mkdir(exist_ok=True,parents=True)
if not __debug__:raise RuntimeError('Keep assertions enabled')


def read(p):
    with p.open(encoding='utf-8-sig',newline='')as s:
        return list(csv.DictReader(s))


def write(name,records):
    with (dest/name).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(records)


def known(a):
    return '' if a in ('TBD','','NA','N/A','—','-')else a


public=read(root/'BOM.csv')
# This study retains the original projection and ten category labels across BOM revisions.
schema='line_id system item part_reference quantity unit make_buy status basis_or_open_issue evidence currency unit_price extended_price reference_date'.split()
assert list(public[0])[:len(schema)]==schema
assert hashlib.sha256((root/'BOM.csv').read_bytes()).hexdigest()==next(
    line.split('  ',1)[0] for line in (root/'SHA256SUMS').read_text().splitlines() if line.endswith('  BOM.csv'))
ids={r.get('prior_line',r['line_id']) for r in public}
groups={'COMP-02':'Compute','SKIN-01':'Shell','AUD-01':'Audio','AUD-02':'Audio',
        'SENS-01':'Survey','SENS-02':'Survey',**{'HEAD-0'+str(i):'Articulated head' for i in range(1,5)}}
assert set(groups)<=ids
core=read(root/'cad/parts.csv')
old={r['id']:r for r in core if r['revision']=='L3'}
neck={r['id']:r for r in core if r['revision']=='F3'}
members={r['id']:r for r in read(l8/'native/members.csv')}
rev=read(here.parent/'cad/register.csv')
published={k for k in old.keys()&members.keys() if abs(float(old[k]['volume_mm3'])-float(members[k]['volume_mm3']))<.01 and
           max(abs(float(x)-float(y))for x,y in zip(old[k]['bounds_mm'].split(),members[k]['bounds_mm'].split()))<.01}
assert len(published)==754 and len(old)==776 and len(neck)==16
proposals=read(here/'mech-prices.csv')+read(here/'eye-prices.csv')+read(here/'neck-prices.csv')
priced={r['line']:r for r in proposals}
assert len(priced)==len(proposals)
mapping=[]
baskets=[]
prefix='hardware/head/h48/l9/'
src='hardware/head/h48/l8/bom/C7B-installed.csv'
m8='https://www.tme.eu/ae/en/details/b8x18_bn19/bolts/bossard/1020862/'
m5='https://eshop.wuerth.de/Hexagon-Socket-Head-Cap-Screw-ISO-4762-DIN-912-steel-109-plain-SCR-CYL-ISO4762-109-HS4-M5X16/00805%20%2016.sku/en/US/EUR/'
roles={'logic':'COMP-02','eye':'HEAD-02','cartridge':'HEAD-02','mast':'HEAD-04'}
for version in ['S30','L9','BODY']:
    ledger=[]
    def add(code,group,description,ref,qty,unit,mode,status,note,url,parts,price=('', '', '', '')):
        assert group in ids and parts
        assert len(price)==4
        lid=version+'-'+code
        if code.startswith('N') and code in priced:
            offer=priced[code]
            assert int(offer['required_qty'])==qty and offer['mpn']==ref
            url=offer['reference_url']
            note+=' '+offer['notes']
            status+=' / '+offer['status']
            price=(offer['currency'],offer['unit_price'],offer['extended_installed'],known(offer['price_date']))
        ledger.append(dict(zip(schema,[lid,groups[group],description,
             ref or 'TBD',qty,unit,mode,status,note,url or prefix+'bom/README.md',*price],strict=True)))
        mapping.append(dict(scope=version,line_id=lid,rollup_reference=group,occurrences=len(parts),cad_ids='|'.join(parts)))
    if version=='BODY':
        for r in read(here/'audio.csv'):
            if not int(r['cad_count']):continue
            key=r['line']
            sub=int(key[2:])
            group='SENS-01' if sub==9 or 29<=sub<=35 else 'SENS-02' if sub==10 else 'AUD-01' if sub in (1,2,3,4,7,18,19,23,25) else 'SKIN-01' if sub>=36 else 'AUD-02'
            cost=known(r['line_USD'])
            q=r['installed_qty']
            price=('USD',str(D(cost)/D(q)),cost,r['review_UTC'])if cost else ('','','','')
            mpns=['3421','4864','1825264-2','SN74LVC2G17DBVR','3006','3968','L-934LID','13-8316','82635DSD455','DFR1138']
            part=mpns[sub-1] if sub<=len(mpns) else 'TBD'
            mode=('Buy' if cost or sub in (12,13,14,27,28,31,32,35,38) else 'Fabricate' if sub in
                  (11,15,16,17,18,19,20,22,23,24,26,29,30,36,37) else 'Review')
            add(key,group,r['candidate'],part,q,r['unit'],mode,r['status'],r['notes'],next((v for v in [r['offer_source'],r['source']] if v.startswith('https')),prefix+'bom/audio.csv'),r['s30_ids'].split('|'),price)
        expected={i for r in read(here/'audio.csv') if int(r['cad_count'])for i in r['s30_ids'].split('|')}
        assert len(expected)==128 and expected<={r['id']for r in core}-{*old,*neck}
    else:
        for r in read(l8/'bom/C7B-installed.csv'):
            k=r['line']
            parts=r['cad_ids'].split('|')
            if version=='S30':
                assert not (set(parts)&published)or set(parts)<=published
                if not set(parts)<=published:continue
            if version=='L9'and k=='B169':continue
            category='HEAD-03'if r['assembly']=='D1' or k=='B018'else roles.get(r['block'],'HEAD-01')
            kind=r['kind']
            make='Gauge only'if kind=='gauge'else 'Fabricate'if kind in ('mold','custom','PCB')else 'Buy and machine'if kind=='blank'else 'Buy'
            quote=priced.get(k,{})
            if quote:
                target={'B012':r['cad_g'],'B014':r['solids']}.get(k,r['qty'])
                assert D(quote['required_qty'])==D(target),(k,quote)
            amount=known(quote.get('extended_installed',''))
            price=(quote['currency'],known(quote['unit_price']),amount,known(quote['price_date']))if amount else ('','','','')
            if amount:assert D(amount)>0 and price[0] and D(price[1])>0,(k,quote)
            note=quote.get('notes',r['hold_or_inclusion']) or 'Drawing or purchased specification pending.'
            add(k,category,r['item'],known(quote.get('mpn',''))or (r['item']if kind in ('module','bearing','SMT','belt')else k),
                quote.get('required_qty',r['qty']),quote.get('unit',r['unit']),make,quote.get('status','Unpriced candidate'),note,
                known(quote.get('reference_url',''))or r['source_url']or src,parts,price)
        def basegroup(suffix,code,item,reference,note,mode,url=''):
            parts=sorted(k for k in neck if suffix(k))
            add(code,'HEAD-01',item,reference,len(parts),'ea',mode,'Hold',note,url or 'cad/parts.csv',parts)
        basegroup(lambda k:'_M'not in k,'N01','Neck plate with pilots','F3','Material, tap strength and pilot fit unqualified.','Fabricate')
        basegroup(lambda k:'_M5x16_'in k,'N02','Retained plate anchor M5 x 16','F3 lower anchor gauge','Confirm actual head and backing before selection.','Buy')
        if version=='S30':
            for i,k in enumerate(sorted(old.keys()-published),1):
                group='HEAD-04' if 'riser'in k else 'HEAD-01'
                add('X%02d'%i,group,k,k,1,'occurrence','Review','Unresolved S30 only',
                    'No matching later solid. This references a single CAD occurrence only. Confirm grouping and material before pricing.','cad/parts.csv',[k])
            basegroup(lambda k:k.endswith('_M8x18'),'N03','M8 x 18 button cap','Bossard 1020862','Flush tip. No tolerance for extension below the plate.','Buy',m8)
            basegroup(lambda k:'backup_M5'in k,'N04','M5 x 16 backup','Würth 00805 16','Nominal plain tap overlap 8 mm. No fastener capacity credit.','Buy',m5)
            expected=old.keys()|neck.keys()
        else:
            for n,(start,description,ref,mode,url,condition)in enumerate([
                ('M8','M8 x 18 button cap','Bossard 1020862','Buy',m8,'AF5 gauge. Check tip and head seating.'),
                ('M5','M5 x 16 backup','Würth 00805 16','Buy',m5,'AF4 gauge. Verify thread form.'),
                ('shim','15 x 8.50 x 1.60 relief washer','N9 custom','Fabricate','','Precision hardened shim. Stock flat washer is not a substitute.'),
                ('fixed','Recessed neck guard','N9 fixed','Fabricate','','Four different handed pieces. Bearing and pilot checks pending.'),
                ('door','Sliding cover','N9 door','Fabricate','','Navy PETG. Retraction hardware separate.'),
                ('insert','M3 x 5.7 receiver','ruthex RX-M3x5.7','Buy','https://www.ruthex.de/en/products/ruthex-gewindeeinsatz-m3-100-stuck-rx-m3x5-7-messing-gewindebuchsen','100 pack candidate. Check shared stock, hole and depth on coupons.'),
                ('cap','M3 x 16 socket cap','SSCF-M3-16-A2-BL','Buy','https://accu-components.com/au/metric-cap-head-screws/152198-SSCF-M3-16-A2-BL','Check AF2.5 recess depth, lot dimensions and positive capture.'),
                ('rivet','Formed keeper pin','N9 custom 1.6 mm','Fabricate','','Grip 13 mm. Two formed heads require verified tooling and containment.')],3):
                parts=[r['id'] for r in rev if r['id'].startswith('N9_'+start+'_')]
                add('N%02d'%n,'HEAD-01',description,ref,len(parts),'ea',mode,'Hold',condition,url or prefix+'cad/register.csv',parts)
            expected=((members.keys()|neck.keys())-{r['replaces']for r in rev})|{r['id']for r in rev}
    occurrences=[k for r in mapping if r['scope']==version for k in r['cad_ids'].split('|')]
    assert Counter(occurrences)==Counter(sorted(expected))
    assert len({r['line_id']for r in ledger})==len(ledger)
    write(version+'.csv',ledger)
    costed=[r for r in ledger if r['extended_price']]
    if version!='BODY':
        packs={}
        for row in costed:
            offer=priced[row['line_id'].split('-')[1]]
            key=(offer['mpn'],offer['currency'],offer['unit'],offer['pack_qty'],offer['price_per_pack'],offer['reference_url'])
            packs.setdefault(key,[]).append(row)
        for (mpn,currency,unit,pack,each,url),entries in packs.items():
            qty=sum(D(r['quantity']) for r in entries)
            installed=sum(D(r['extended_price']) for r in entries)
            count=(qty/D(pack)).to_integral_value(rounding='ROUND_CEILING')
            assert abs(installed-D(each)*qty/D(pack))<D('0.000001')
            date={r['reference_date'] for r in entries}
            assert len(date)==1
            baskets.append(dict(scope=version,lines='|'.join(r['line_id'] for r in entries),part=mpn,required=qty,
                  unit=unit,units_per_offer=pack,offers=count,currency=currency,per_offer=each,stock_cost=count*D(each),
                  allocated=installed,reference_date=date.pop(),source=url))
    print(version,'groups',len(ledger),'occurrences',len(occurrences),'price rows',len(costed),
          'by currency',Counter(r['currency']for r in costed))
write('coverage.csv',mapping)
write('stock.csv',baskets)
