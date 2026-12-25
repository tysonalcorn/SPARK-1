"""Check or refresh the reviewed BOM summary and snapshot inventories. Standard library only."""
from pathlib import Path
import argparse,csv,hashlib,io
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
if not __debug__:
    raise RuntimeError('Run with checks enabled')
def read(path):
    with (ROOT/path).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))
def money(x):
    return f"{x.quantize(D('.01'),rounding=ROUND_HALF_UP):,.2f}"
def cost(group,cc='USD'):
    return sum((D(x['extended_price']) for x in group if x['currency']==cc),D(0))
def verify():
    b=read('BOM.csv')
    by={r['line_id']:r for r in b}
    assert len(by)==len(b) and '' not in by
    regs=read('cad/parts.csv')
    link=read('validation/bom-occurrences.csv')
    prints={r['id']:r['member']for r in read('print/index.csv')}
    assert len(prints)==len(read('print/index.csv')) and set(prints)<={r['id']for r in regs}
    counts=Counter(x['line_id']for x in link)
    assert set(counts)<=set(by)
    for r,x in zip(regs,link,strict=True):
        assert r['id']==x['cad_id'] and all(x[k]==r[k] for k in ['position','module','revision'])
        assert x['mesh_member']==prints.get(x['cad_id'],'')
    for r in b:
        k=r['line_id']
        assert all(v is not None and not v.lstrip().startswith(('=','@','+','-')) for v in r.values()),k
        assert int(r['cad_records'])==counts[k],k
        assert r['quantity']=='TBD' or D(r['quantity'])>=0,k
        url=r['evidence']
        if not url.startswith('https://'):
            p=(ROOT/url).resolve()
            assert p.is_relative_to(ROOT) and p.is_file(),k
        else:
            t=urlsplit(url)
            assert t.hostname and not t.username and not t.password,k
        if r['extended_price']=='TBD':
            assert not r['currency'] and r['unit_price']=='TBD',k
            continue
        assert r['currency'] in ('USD','EUR') and r['reference_date']!='TBD',k
        assert url.startswith('https://') or r['cost_basis']=='ALLOW',k
        n=D(r['order_count'])
        assert n>0 and D(r['unit_price'])>0 and abs(n*D(r['unit_price'])-D(r['extended_price']))<D('.0005'),k
        if r['pieces_per_order_unit'].isdigit():
            assert n*D(r['pieces_per_order_unit'])>=D(r['quantity']),k
    assert {x['scope'] for x in b}=={'Vehicle','Charger','Trial','Video test','Fixture','Future','Spare','Gauge','Rejected','Alternative','Feed reference','Earlier comparison','Unavailable'}
    assert all(x['scope']=='Vehicle' for x in b if x['line_id'] in {'E-G-S','E-G-E','E-G-W','PWR-01'})
    assert by['PWR-03']['scope']=='Charger'
    joins=read('validation/bom-inputs.csv')
    assert Counter(r['study']for r in joins)=={'EE29':153,'EE32':65,'G33':50,'Head S30':242,'Body S30':41}
    assert len({(r['study'],r['study_line'])for r in joins})==len(joins)
    for row in joins:
        assert set(row['mapped_lines'].split('|'))<=set(by)
    assert len(set(x['prior_line'] for x in b)-{'NEW'})==40
    assert sum(int(by[k]['quantity']) for k in ('ME-ST03','S-C24F_14122_R546','S-C24S_14122_R657'))==38
    assert by['FR-015']['extended_price']==by['FR-068']['extended_price']=='TBD'
    assert D(by['ME-ST01']['quantity'])==3*84+3*104+6*230
    assert by['S30-B020']['quantity']=='56' and D(by['S30-B020']['order_count'])==12
    assert not any(r['scope']=='Vehicle' and r['extended_price']!='TBD' and not r['evidence'].startswith('https://') for r in b)
    # S30 ownership anchors. The crosswalk is many-to-one in general.
    owners={r['cad_id']:r['line_id'] for r in link}
    assert len(owners)==len(link)
    refs={(r['study'],r['study_line']):r for r in joins}
    for key,part in [('PWR-01','B24_ABL_024030P'),('SENS-01','IO14_D455'),
                     ('COMP-01','C24_Pi5'),('AUD-02','AD_3968_speaker_basket')]:
        assert owners[part]==key,part
        assert refs['EE32',key]['mapped_lines']==key,key
    for key in ('ME-ST01','ME-ST02','ME-ST03'):
        assert refs['G33',key]['mapped_lines']==key,key
    assert {r['line_id']for r in link if '14122'in r['cad_id']}=={
        'ME-ST03','S-C24F_14122_R546','S-C24S_14122_R657'}
    assert sum(owners[part]=='ME-ST03'for part in owners if '14122'in part)==30
    assert all(owners[part]=='STR-05' for part in owners if part.startswith('C30_M8_'))
    assert by['STR-05']['quantity']=='6' and D(by['STR-05']['order_count'])==1
    assert D(by['STR-05']['pieces_per_order_unit'])==100
    assert sum(v=='S30-N03' for v in owners.values())==4
    return b,len(regs),len(prints)

def render(write=False):
    from procure import tables,costs
    b,n,m=verify()
    v=[r for r in b if r['scope']=='Vehicle']
    orders,d,review=tables(b,read,write)
    shop,poly=costs(b,read,write)
    by=Counter(o['pricing'] for o in orders)
    assert by['Referenced']==76 and len(orders)==193
    lines=['## Bill of materials (BOM)','',
        '[Order groups](procurement/orders.csv) · [Price inquiries](procurement/inquiries.csv) · [Workshop estimates](procurement/allowances.csv) · [Engineering register](BOM.csv) · [How to read and update](docs/bom.md)','',
        f"**Parked S30 · ${money(cost(v))} in partial purchase references.** Of {len(orders)} potential order groups, {by['Referenced']} have catalog or historical prices, {by['Price inquiry']} have a specific part and quantity for a price inquiry, {by['Specify first']} need specification or compatibility decisions, and one has a filament estimate. No supplier contact or purchases. The complete vehicle cost remains open.",'',
        '| Vehicle orders by owner | Reference USD | Priced groups | Price inquiries | Specify first |',
        '|---|---:|---:|---:|---:|']
    groups=[('Frame, shell and tray',('Structure','Shell','Tray','Workshop')),
            ('Drive and carriers',('Mobility',)),('Arm and gripper',('Arm',)),('Power',('Power',)),
            ('Compute and survey',('Compute','Survey')),('Head and audio',('Head','Audio')),('Computer assist',('Workstation',))]
    assert {x['system'] for x in v}=={k for _,ss in groups for k in ss}
    for label,systems in groups:
        part=[x for x in orders if x['group'] in systems]
        usd=cost(part)
        count=Counter(o['pricing'] for o in part)
        lines.append(f"| {label} | {('$'+money(usd)) if usd else 'TBD'} | {count['Referenced']} | {count['Price inquiry']} | {count['Specify first']} |")
    lines.extend(['',
        f"[Sourcing checks](procurement/sourcing/README.md) found $34.46 in comparison prices for two of those nine items. These comparisons remain outside the subtotal. **Separate allowances.** [Printing](procurement/filament/README.md) covers {m} candidates in nine estimated spools for ${money(poly)}. [Fabrication](procurement/README.md) models ${money(shop)} for selected materials and operations across 15 lots. These planning scenarios exclude unquoted work, shipping, tax and testing. The charger and test equipment have separate scopes.",'',
        f"The {len(v)} vehicle entries include [248 review rows](procurement/review.csv). Of these, {review['MAKE']} go to fabrication, {review['PRINT']} to printing, {review['INCLUDED']} belong to other items, {review['ANNOTATION']} describe finishes, {review['OPEN_BUY']} identify possible purchases and {review['OPEN_FUNCTION']+review['OPEN_SERVICE']} require engineering or service decisions.",'',
        f"All {len(b)} lines and {n:,} [CAD records](validation/bom-occurrences.csv) remain traceable. The [open requirements](procurement/requirements.csv) include load arrest and gripper sensing. **Procurement, fabrication and operation remain on hold.**",''])
    print(len(orders),'order groups',by,'reference',money(cost(v)),'allowances',shop,poly)
    return '\n'.join(lines)+'\n'


def update(write=False):
    page=ROOT/'README.md'
    text=page.read_text(encoding='utf-8')
    start=text.index('## Bill of materials (BOM)')
    stop=text.index('\n## ',start+1)+1
    expected=text[:start]+render(write)+text[stop:]
    inv={r['path']:r['purpose']for r in read('FILES.csv')}
    inv.update({'docs/bom.md':'BOM method and exclusions','tools/bom.py':'BOM and manifest verification',
                'validation/bom-inputs.csv':'Electrical and mechanical proposal reconciliation',
                'validation/bom-occurrences.csv':'Mapping of CAD and print records to the BOM'})
    for p in ['procurement/README.md', 'procurement/allowances.csv', 'procurement/filament/README.md', 'procurement/filament/colors.csv', 'procurement/filament/crosswalk.csv', 'procurement/filament/mass.py', 'procurement/filament/meshes.csv', 'procurement/filament/prices.csv', 'procurement/filament/scenarios.csv', 'procurement/inquiries.csv', 'procurement/lots.csv', 'procurement/orders.csv', 'procurement/rates.csv', 'procurement/requirements.csv', 'procurement/review.csv', 'procurement/sourcing/README.md', 'procurement/sourcing/buy-review.csv', 'tools/procure.py']:
        inv[p]="Procurement and estimate controls" if p.endswith(".py") else "S30 "+p.replace("/", " ").split(".")[0].replace("_"," ")
    assert not {'FILES.csv','SHA256SUMS'}&inv.keys()
    if write:
        page.write_text(expected,encoding='utf-8')
    assert page.read_text(encoding='utf-8')==expected,'Stale BOM summary'
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['path','bytes','sha256','purpose'])
    sums={}
    for path,purpose in sorted(inv.items()):
        p=ROOT/path
        assert p.resolve().is_relative_to(ROOT) and not p.is_symlink() and p.is_file(),path
        data=p.read_bytes()
        sums[path]=hashlib.sha256(data).hexdigest()
        w.writerow([path,len(data),sums[path],purpose])
    raw=out.getvalue().encode()
    sums['FILES.csv']=hashlib.sha256(raw).hexdigest()
    listing=''.join(f'{sums[path]}  {path}\n'for path in sorted(sums)).encode()
    for k,data in [('FILES.csv',raw),('SHA256SUMS',listing)]:
        if write:(ROOT/k).write_bytes(data)
        assert (ROOT/k).read_bytes()==data,k
    print(len(inv),'registered payload files. Review any new paths before staging.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--refresh',action='store_true',help='Update the README block plus the reviewed inventory and checksums')
    update(parser.parse_args().refresh)
