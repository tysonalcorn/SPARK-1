"""Resolve the Head/Review register subset in the public S30 branch. No wholesale BOM updates."""
import hashlib,csv,sys,math
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent


def read(f):
    with f.open()as s:return list(csv.DictReader(s))


def emit(f,data):
    with (D/f).open('w')as w:
        out=csv.DictWriter(w,fieldnames=list(data[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(data)


def build(base):
    ref=base/'BOM.csv'
    assert hashlib.sha256(ref.read_bytes()).hexdigest()=='e4e2b4c2443b7e2591563097348b3f8d2cd4b88d04e4a97ec692130f59ad3a5c'
    parts={r['id']:r for r in read(base/'cad/parts.csv')}
    line={r['line_id']:r for r in read(ref) if r['system']=='Head'and r['scope']=='Vehicle'and r['make_buy']=='Review'}
    cross={r['line_id']:r['cad_ids']for r in read(D.parent/'l9/bom/coverage.csv')if r['scope']=='S30'}
    summary=[]
    gaps={'E-H-PROT':'Independent protector design absent. Require EE channel allocation and a separated proof fixture.',
          'E-H-TAIL':'No qualified cable lengths, terminations, connector-lock or heat-spreader assignment.',
          'E-Y2':'No independent output sensor, index comparator or overspeed implementation allocated.'}
    for k in line:
        row=line[k]
        note=''
        if k in gaps:
            assert row['cad_records']=='0'
            cad=group='';note=gaps[k];kind='Unallocated'
        else:
            n=int(k.split('-X')[1])
            cad=cross[k]
            assert row['item']==cad and row['quantity']==row['cad_records']=='1'
            if 6<=n<=9:
                group='socket';kind='Additional purchase'
                note='Four cap gauges. Screen Ø5.68 max against Ø5.4 gauge. Merge with B204 offer.'
            elif 10<=n<=13:
                group='insert';kind='Existing pack'
                note='Four shoe inserts in addition to the four lip positions. Shared B206 pack, not the same occurrences.'
            elif n>=21:
                group='hex';kind='Additional purchase'
                note='M3 hex in two 5.50 AF × 2.4 pockets. Verify flats, finish, locking and tool engagement.'
            else:
                group='PETG-ivory' if n>=14 else 'PETG-navy'
                kind='Print allowance'
                note='Stationary appearance or support trial. No optics or structural credit.'
                if n==5:note='Legacy cup name denotes physical iris support. No display purchase or illumination board here.'
        part=parts.get(cad,{})
        summary.append(dict(line_id=k,quantity=row['quantity'],unit=row['unit'],cad_id=cad,kind=kind,group=group,
                            volume_mm3=part.get('volume_mm3',''),notes=note))
    assert Counter(x['kind']for x in summary)=={'Unallocated':3,'Existing pack':4,'Additional purchase':6,'Print allowance':12}
    emit('review-map.csv',summary)
    spend=[]
    for group in sorted(set(x['group']for x in summary)-{''}):
        records=[x for x in summary if x['group']==group]
        n=len(records)
        if group.startswith('PETG'):
            g=sum(float(rec['volume_mm3'])for rec in records)*.001*1.27
            feed=g*1.25/.85
            machine=feed/18
            labor=(20+8*n)/60
            cost=feed*.01899+machine*1+labor*28.25*1.35
            spend.append(dict(group=group,occurrences=n,net_g=round(g,3),yielded_g=round(feed,3),
                         machine_h=round(machine,3),touch_h=round(labor,3),stock='Bambu PETG HF proxy, shared kg spool',
                         source='https://us.store.bambulab.com/products/petg-hf?id=654943233990885389',
                         priced_order_usd='',allocation_usd='',allowance_usd=round(cost,2)))
        else:
            product,source,allocation,order={
                'socket':('Bolt Depot 6380 A2 M3 x 10','https://boltdepot.com/Product-Details?product=6380',.06*n,.06*n),
                'hex':('Bolt Depot 4783 M3 x 0.5','https://boltdepot.com/Product-Details?product=4783',.05*n,.05*n),
                'insert':('ruthex GE-M3x57-001 from B206','https://www.3djake.com/ruthex/threaded-insert-m3-100-pieces',8.01*n/100,'included in B206')
                }[group]
            spend.append(dict(group=group,occurrences=n,net_g='',yielded_g='',machine_h='',touch_h='',stock=product,
                              source=source,priced_order_usd=order,allocation_usd=allocation,allowance_usd=''))
    emit('review-groups.csv',spend)


if __name__=='__main__':build(Path(sys.argv[1]))
