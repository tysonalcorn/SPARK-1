"""Derive the order, requirement and shop views from the reviewed S30 register."""
import csv,io
from collections import Counter,defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def usd(v):
    return str(D(v).quantize(D('.01'),rounding=ROUND_HALF_UP))
def write_table(file,rows,write):
    assert rows,file
    file=ROOT/file
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    if write:file.write_text(out.getvalue(),encoding='utf-8')
    assert file.read_bytes()==out.getvalue().encode(),f'Run python3 -B tools/bom.py --refresh for {file.name}'

QUOTE=set('E-MOTOR E-X1 E-X2 PWR-06 S30-B043 SENS-05 ME-16 S30-N04 E-J2-C'.split())
def tables(b,read,write=False):
    v={r['line_id']:r for r in b if r['scope']=='Vehicle'}
    lots={r['lot_id']:r for r in read('procurement/lots.csv')}
    assert len(lots)==16 and all(r['owner_id']in v for r in lots.values())
    l=read('validation/bom-occurrences.csv')
    part={r['id']:r for r in read('cad/parts.csv')}
    d=Counter(r['cost_disposition']for r in v.values())
    owners=defaultdict(list)
    for r in b:
        k=r['line_id']
        p=r['procurement_id']
        typ=r['cost_disposition']
        if k not in v:
            assert typ=='EXCLUDED',k
            continue
        assert typ in {'PRICED_BUY','OPEN_BUY','INCLUDED','MAKE','PRINT','ANNOTATION','OPEN_FUNCTION','OPEN_SERVICE'},k
        assert p in v or p in lots,(k,p)
        assert r['cost_reason'] and r['price_action'],k
        if typ in ('PRICED_BUY','OPEN_BUY'):
            assert p==k,(p,k)
        if r['extended_price']!='TBD':
            assert typ in ('PRICED_BUY','INCLUDED') and p in v and v[p]['cost_disposition']=='PRICED_BUY',k
        if typ=='PRICED_BUY':assert r['extended_price']!='TBD',k
        if typ=='INCLUDED':assert p!=k,k
        owners[p].append(r)
    assert len(v)==591 and len(b)==712 and len(l)==2033
    for r in l:
        k=r['line_id']
        item=next(z for z in b if k==z['line_id'])
        for key in ('cost_disposition','procurement_id'):assert r[key]==item[key],(key,k)
    assert v['ME-34']['procurement_id']=='ME-32' and v['ME-36']['procurement_id']=='ME-35'
    for i in range(23,32):assert v['ME-'+str(i)]['procurement_id']=='LOT-ARM'
    for k in ('STOW','E-HAND'):assert v[k]['cost_disposition']=='OPEN_FUNCTION'
    review=Counter(r['status'] for r in v.values() if r['make_buy']=='Review')
    assert sum(review.values())==248
    orders=[]
    for k in sorted(v):
        z=v[k]
        if z['cost_disposition'] not in ('PRICED_BUY','OPEN_BUY'):continue
        linked=owners[k]
        counts=[r for r in linked if r['extended_price']!='TBD' or r is z]
        amt=sum((D(r['extended_price'])for r in counts if r['extended_price']!='TBD'),D('0'))
        # Preserve split demand when prices are per piece and the source rows own disjoint positions.
        if len(counts)>1:
            assert len({(D(r['unit_price']),r['currency']) for r in counts})==1,k
        n=','.join(r['line_id']for r in counts)
        # Linked detail and cuts stay traceable but do not add purchase units.
        direct=[r for r in linked if r is z or r['price_action']=='group_quantity']
        covered={'group_quantity','conditional_pack','within_scope','stock_cut'}
        assert all(r is z or r['price_action'] in covered for r in linked),k
        def u(r):
            return 'ea' if r['unit']=='each' else r['unit']
        assert all(u(r)==u(z) for r in direct),k
        qty=sum(D(r['quantity'])for r in direct) if all(r['quantity']!='TBD'for r in direct)else 'TBD'
        held=sum(D(r['quantity'])for r in linked if r['price_action']=='conditional_pack')
        if amt and qty!='TBD' and all(r['pieces_per_order_unit'].isdigit()for r in counts):
            assert qty+held<=sum(D(r['pieces_per_order_unit'])*D(r['order_count'])for r in counts),k
        if k=='PWR-01':assert qty==1,k
        if k=='ME-ST01':assert qty==1944,k
        status='Referenced' if amt else ('Price inquiry' if k in QUOTE else 'Estimate only' if k=='SKIN-02' else 'Specify first')
        if status=='Price inquiry':
            assert z['evidence'].startswith('https://') and qty!='TBD' and z['part_reference']!='TBD'
        orders.append(dict(order_id=k,group=z['system'],pricing=status,conditional_extra=held,
            item=z['item'],reference=z['part_reference'],demand_quantity=qty,unit=z['unit'],
            order_count=str(sum(D(r['order_count'])for r in counts)) if amt else z['order_count'],
            order_unit=z['order_unit'],per_order_unit=z['pieces_per_order_unit'],currency=z['currency'],
            unit_price=z['unit_price'],extended_price=str(amt) if amt else 'TBD',
            price_basis=z['cost_basis'],reference_date=z['reference_date'],evidence=z['evidence'],
            price_contributors=n if amt else 'TBD',linked_rows='|'.join(r['line_id']for r in linked),note=z['cost_reason'],
            gate=z['basis_or_open_issue']))
    assert sum(D(o['extended_price'])for o in orders if o['currency']=='USD')==sum(D(o['extended_price'])for o in v.values()if o['currency']=='USD')
    assert next(o['demand_quantity']for o in orders if o['order_id']=='ME-ST03')==38
    evidence=read('procurement/sourcing/buy-review.csv')
    raw={r['line_id']:r for r in evidence}
    assert len(evidence)==len(raw)==102
    assert set(raw)=={k for k,r in v.items() if r['make_buy']in ('Buy','Buy / fabricate') and r['extended_price']=='TBD'}
    for k,e in raw.items():
        assert all(e[f]==v[k][f] for f in ('quantity','unit','item','system','make_buy','part_reference')),k
        if e['extended_price']:
            assert e['currency']=='USD' and e['evidence'].startswith('https://') and e['pool_owner']in raw,k
            value=D(e['extended_price'])
            assert abs(value-D(e['unit_price'])*D(e['order_count']))<D('.005'),k
            if k!=e['pool_owner']:assert not value and raw[e['pool_owner']]['extended_price'],k
    assert sum(D(e['extended_price'] or '0')for e in evidence)==D('702.32')
    for o in orders:
        k=o['order_id']
        e=raw.get(k,{})
        o['study_basis']=e.get('eligibility','')
        # Keep quantity covered by each comparison distinct from grouped order demand.
        parts=[raw[i] for i in o['linked_rows'].split('|') if i in raw and raw[i]['extended_price']]
        amount=sum((D(r['extended_price']) for r in parts),D(0))
        o['comparison_only_usd']=usd(amount) if amount else ''
        o['comparison_pool']='|'.join(dict.fromkeys(r['pool_owner'] for r in parts)) or e.get('pool_owner','')
        o['comparison_scope']=' | '.join(
            f"{r['line_id']} x {r['quantity']} {r['unit']} in {r['pool_owner']} pool of {r['pool_demand']}"
            for r in parts)
        o['comparison_url']=e.get('evidence','')
        if e.get('eligibility')=='matched':
            assert o['pricing']=='Price inquiry'
            assert k in ('SENS-05','E-J2-C')
    assert sum(D(o['comparison_only_usd']) for o in orders if o['study_basis']=='matched')==D('34.46')
    assigned={i for o in orders for i in o['linked_rows'].split('|')}
    outside={i for i,r in raw.items() if i not in assigned and D(r['extended_price'] or 0)>0}
    assert outside=={'USB-01','USB-06'} and all(v[i]['cost_disposition']=='OPEN_FUNCTION' for i in outside)
    assert sum(D(raw[i]['extended_price']) for i in outside)==D('188.40')
    assert sum(D(o['comparison_only_usd'] or 0) for o in orders)==D('513.92')
    assert next(o['comparison_only_usd'] for o in orders if o['order_id']=='FR-015')=='30.34'
    write_table('procurement/orders.csv',orders,write)
    assert {o['order_id'] for o in orders if o['pricing']=='Price inquiry'}==QUOTE
    write_table('procurement/inquiries.csv',[o for o in orders if o['pricing']=='Price inquiry'],write)
    opens=[dict(line_id=k,system=r['system'],category=r['cost_disposition'],item=r['item'],needed=r['price_action'],
         reason=r['cost_reason'],link=r['procurement_id'],evidence=r['evidence'])for k,r in v.items()if r['cost_disposition'] in ('OPEN_FUNCTION','OPEN_SERVICE')]
    write_table('procurement/requirements.csv',opens,write)
    buckets=sorted({r['cost_disposition']for r in v.values()})
    groups=[]
    for status in list(sorted(review))+['All review rows']:
        q=Counter(r['cost_disposition']for r in v.values() if r['make_buy']=='Review' and r['status']in ([status] if status in review else list(review)))
        groups.append(dict(source_status=status,rows=sum(q.values()),**{k:q[k]for k in buckets}))
    write_table('procurement/review.csv',groups,write)
    return orders,d,groups[-1]

def costs(b,read,write):
    lots=read('procurement/lots.csv')
    steps={r['lot_id']:r for r in read('procurement/rates.csv')}
    assert set(steps)=={r['lot_id']for r in lots}-{'LOT-PRINT'}
    c=read('validation/bom-occurrences.csv')
    cad={r['id']:r for r in read('cad/parts.csv')}
    result=[]
    for lot in lots:
        k=lot['lot_id']
        ids=[r['line_id']for r in b if r['procurement_id']==k]
        z=[r for r in c if r['procurement_id']==k]
        assert ids
        cm=sum((D(cad[r['cad_id']]['volume_mm3'])/1000 for r in z),D(0))
        if k=='LOT-PRINT':
            assert len(z)==62 and len(ids)==58
            continue
        a=steps[k]
        labor=D(a['setups'])*D(a['setup_min'])+D(a['cycles'])*D(a['cycle_min'])+D(a['inspect_min'])
        if a['basis']=='metal':
            raw=D('420.98')*cm/(288*D('2.54')**3)
        else:
            raw=D(a['raw_usd'])
        nominal=raw/D(a['yield_fraction'])
        hr=labor/60
        svc=hr*D(a['rate'])
        result.append(dict(lot=k,coordinator=lot['owner_id'],bom_lines=len(ids),cad_records=len(z),
                       linked_volume_cm3=usd(cm),process=a['operation'],hours=usd(hr),shop_usd=usd(svc),
                       stock_usd=usd(nominal)if raw else 'Covered portion only',
                       partial_usd=usd(nominal+svc),low_usd=usd(nominal*D('.8')+svc*D('.65')),
                       high_usd=usd(nominal*D('1.35')+svc*D('1.6')),limits=a['scope_limit'],
                       contributors='|'.join(ids)))
    write_table('procurement/allowances.csv',result,write)
    f=read('procurement/filament/scenarios.csv')
    planning=next(r for r in f if r['case']=='planning')
    assert sum(D(r['historic_feed_g'])for r in read('print/index.csv'))==D(planning['historical_g'])
    assert D(planning['whole_spools_usd'])==D('197.91')
    return sum(D(t['partial_usd']) for t in result),D(planning['whole_spools_usd'])
