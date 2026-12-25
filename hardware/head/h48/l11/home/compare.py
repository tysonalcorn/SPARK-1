"""L11 cost sensitivity for the parked S30 head and stationary audio. Standard library only."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import csv
import hashlib
import io
import math

HERE = Path(__file__).resolve().parent
L10 = HERE.parents[1] / 'l10'
ROOT = HERE.parents[4]
DATE = '2026-12-25'
SNAPSHOT = 'e4e2b4c2443b7e2591563097348b3f8d2cd4b88d04e4a97ec692130f59ad3a5c'
args = ArgumentParser(description=__doc__)
args.add_argument('--bom', type=Path, help='Check the full 712-line canonical BOM when supplied')
args.add_argument('--write', action='store_true', help='Regenerate only the local comparison CSVs')
args = args.parse_args()
if not __debug__:
    raise RuntimeError('Keep assertions enabled')

def read(name):
    with (L10 / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

outputs = {}
def table(name, columns, data):
    buf = io.StringIO(newline='')
    writer = csv.writer(buf, lineterminator='\n')
    fields = columns.split()
    writer.writerow(fields)
    for row in data:
        assert len(row) == len(fields), row
        writer.writerow([round(v, 6) if isinstance(v, float) else v for v in row])
    outputs[name + '.csv'] = buf.getvalue()

def same(a, b, tol=0.00001):
    assert abs(a - b) < tol, (a, b)

def total(rows, key):
    return sum(float(r[key]) for r in rows)

all_lines = {x['line_id']: x for x in read('order-index.csv')}
vehicle = {k: v for k, v in all_lines.items() if v['scope'] == 'Vehicle'}
assert len(all_lines) == 288 and len(vehicle) == 279
assert total(vehicle.values(), 'cad_records') == 807
if args.bom:
    path = args.bom.resolve()
    assert hashlib.sha256(path.read_bytes()).hexdigest() in (SNAPSHOT,'5f50574148171629cc54b30f80777dc9c4de240417d5c4955c954813700c8107')
    canonical = read(path)
    assert len(canonical) == 712
    selected = {x['line_id']: x for x in canonical if x['system'] in ('Head', 'Audio')}
    assert selected.keys() == all_lines.keys()
    assert all(all(all_lines[i][k] == v for k, v in list(r.items())[:21]) for i, r in selected.items())
    print('Canonical snapshot matches all 288 Head and Audio rows, 21 fields each.')

offers = read('head-offers.csv')
audio = [r for r in read('costaudio/map.csv') if r['scope'] == 'Vehicle']
mapping = read('costmake/mapping.csv')
cuts = read('costmake/blanks.csv')
groups = read('review-groups.csv')
review = read('review-map.csv')
batches = {r['batch']: r for r in read('costmake/batches.csv')}
batch = {k: r for k, r in batches.items() if r['scope'] == 'canonical'}
claimed = [i for x in offers for i in x['line_ids'].split('|')]
claimed += [x['line_id'] for x in audio + mapping]
claimed += [x['line_id'] for x in review if x['kind'] in ('Unallocated', 'Print allowance')]
assert Counter(claimed) == Counter(vehicle.keys())
assert len(offers) == 85 and len(audio) == 28 and len(batch) == 15 and len(mapping) == 120

# Whole orders vs charged pieces. Do not buy the grouped review hardware again.
buys, spend, consumed = [], 0, 0
for r in offers:
    ids = r['line_ids'].split('|')
    qty = float(r['required_qty'])
    same(sum(float(vehicle[i]['quantity']) for i in ids), qty)
    price, cap, cost = r['pack_price_usd'], r['pack_qty'], r['order_usd']
    allocation = excess = 'TBD'
    if cost != 'TBD':
        allocation = qty * float(price) / float(cap)
        excess = float(cost) - allocation
        assert math.ceil(qty / float(cap)) == int(r['orders'])
        same(float(cost), float(price) * int(r['orders']))
        spend += float(cost)
        consumed += allocation
    classes = '|'.join(sorted({vehicle[i]['comparison'] for i in ids}))
    buys.append(['Head', r['line_ids'], r['mpn'], qty, cap, r['orders'], price, cost,
                 allocation, excess, classes, '../../l8/bom/placements.csv' if r['source_url']=='../l8/bom/placements.csv' else r['source_url']])
same(spend, 487.4029)
audio_buys = 0
for r in audio:
    if r['route'] not in ('CARRY', 'BUY', 'BUNDLE'):
        continue
    cost = float(r['purchase_usd'])
    used = float(r['quantity']) * float(r['offer_usd']) / float(r['pieces_per_offer'])
    same(cost, float(r['offers']) * float(r['offer_usd']))
    audio_buys += cost
    buys.append(['Audio', r['line_id'], r['selection'], r['quantity'], r['pieces_per_offer'],
                 r['offers'], r['offer_usd'], cost, used, cost-used, r['route'], r['review_source']])
same(audio_buys, 60.99)
table('orders', 'scope ids offer used pack_qty orders pack_usd order_usd allocated_usd balance_usd basis reference', buys)

# Cut consumption at stock thickness or full bar section. No scrap credit.
stock = []
def reserve(name, unit, count, size, used, cost, source, note):
    assert 0 < used <= count * size + 1e-5
    debit = used / (count * size) * cost
    stock.append([name, unit, count, size, used, count*size-used, cost, debit, cost-debit, source, note])

for kind, size in [('plate',304.8*1219.2), ('bar',609.6), ('F3',609.6), ('pins',304.8), ('lathe',304.8)]:
    r = batch[kind]
    for n in range(1, int(r['stock_count'])+1):
        rows = [x for x in cuts if x['batch'] == kind and int(x['stock']) == n]
        if kind == 'plate':
            used = sum(float(x['reserve_x']) * float(x['reserve_y']) for x in rows)
            end = max(float(x['y_mm']) + float(x['reserve_y']) for x in rows)
            assert max(float(x['x_mm'])+float(x['reserve_x']) for x in rows) <= 304.8
            assert end <= 1219.2
            tail = 1219.2-end
            note = 'Rectangle sum. End strip %.1f mm. Other gaps may be unusable.' % tail
            unit = 'mm2'
        else:
            used = total(rows, 'reserve_y')
            same(used, max(float(x['y_mm']) + float(x['reserve_y']) for x in rows))
            note, unit = 'Full cross section including facing and kerf.', 'mm'
        reserve(kind+'-'+str(n),unit,1,size,used,float(r['unit_USD']),r['reference'],note)

nox = 'https://noxmetals.com/products/'
plate_url = nox+'6061-t651-plate-0-5x12x48-inch?compliance=dfars'
bar_url = nox+'6061-t6511-flat-bar-4x4x12-inch'
for row, amount, link in [(stock[0],377.51,plate_url),(stock[1],192.76,bar_url)]:
    reserve('NOX-'+row[0],row[1],1,row[3],row[4],amount,link,'Alternate only. Replaces corresponding whole lot.')
saddle = next(x for x in audio if x['line_id'] == 'S-AD_Front_saddle')
strip = next(x for x in audio if x['line_id'] == 'S-J24_audio')
reserve('NOX-audio-saddle','mm',1,152.4,152.4,60.57,saddle['review_source'],'3 × 4 in. Single six-inch cut.')
reserve('NOX-audio-strip','mm',1,139.7,27,10.62,strip['review_source'],'Width used includes 24 mm + 3 kerf. Four future strips possible.')
reserve('NOX-audio-saddle-alone','mm',1,457.2,152.4,176.86,saddle['review_source'],'Standalone alternative only. 18 in price to clear minimum with strip.')
reserve('B045 forming','mm2',1,304.8*1219.2,160*160,float(batch['PC']['unit_USD']),batch['PC']['reference'],
        '160 mm square trial blank for 113.1 mm projected diameter. Verify fixture land and thinning. No optical or guard approval.')
reserve('B019','boards',1,3,1,9.21,batch['FR4']['reference'],'Conditional 1.6 mm prototype. B018 excluded.')
reserve('B097','boards',1,3,1,3.03,batch['FR4']['reference'],'Conditional 1.6 mm prototype.')
reserve('Audio mute','boards',1,3,1,2.24,batch['FR4']['reference'],'Inside audio allowance. Routing unresolved.')

# Limit possible owner work to nine detached cosmetic shell pieces.
base_parts = {x['id']: x for x in read(ROOT/'cad/parts.csv')}
prior = {x['id']: x for x in read(ROOT/'print/index.csv')}
prints = [x for x in review if x['kind']=='Print allowance']
review_groups = [x for x in groups if x['group'].startswith('PETG-')]
assert len(prints) == 12 and len(review_groups) == 2
core = [x for x in mapping if x['batch']=='PETG']
skin = [x for x in core if x['line_id']=='S30-B157']
panel_ids = {j: x['line_id'] for x in skin for j in x['cad_ids'].split('|')}
panel_ids.update({x['cad_id']: x['line_id'] for x in prints if x['cad_id'].startswith('H9_panel_')})
assert len(panel_ids) == 9
panels = []
yield_ok = 0.85
for name, line in sorted(panel_ids.items()):
    h = prior[name]
    assert h['color']=='ivory' and int(h['qty'])==1 and h['material']=='PETG Pro'
    assert float(h['historic_edge_mm'])>5 and max(float(h[k+'_mm']) for k in 'xyz') <= 256
    old_g = float(base_parts[name]['volume_mm3']) * .00127 * 1.25/yield_ok
    panels.append([line,name,h['archive'],h['member'],h['review'],old_g,float(h['historic_feed_g']),
                   float(h['historic_feed_g'])/yield_ok,float(h['historic_seconds'])/3600/yield_ok,h['historic_edge_mm']])
table('shell', 'line_id cad_id archive mesh status l10_proxy_g prior_g retry_g retry_h prior_edge_mm',panels)
feed = sum(x[6] for x in panels)
home_g = feed/yield_ok
home_h = sum(x[8] for x in panels)
core_g = total(core,'proxy_g')*1.25/yield_ok
review_g = total(review_groups,'yielded_g')
assert math.ceil((core_g+review_g)/1000) == 3
price = float(batch['PETG']['unit_USD'])
petg_src = batch['PETG']['reference']
reserve('L10 pooled head','g',3,1000,core_g+review_g,3*price,petg_src,'Single test color price proxy. No audio.')
# Budget finish families. Distinct spools for the owner and the paid printer.
ink = {'B052','B055','B067','B069'}
colors = defaultdict(float)
for x in core:
    code = x['line_id'][4:]
    if code == 'B157':
        continue
    family = 'ink' if code in ink else 'orange' if code=='B103' else 'steel gray' if code in ('B065','B168') else 'navy'
    colors[family] += float(x['proxy_g'])*1.25/yield_ok
for x in prints:
    if x['cad_id'] not in panel_ids:
        colors[x['group'][5:]] += float(x['volume_mm3'])*.00127*1.25/yield_ok
colors['ink'] += 18  # consolidated dark audio cup and retainer
for color, grams in sorted(colors.items()):
    n = math.ceil(grams/1000)
    reserve('shop '+color,'g',n,1000,grams,n*price,petg_src,'Separate finish allowance. Confirm actual resin and color.')
n_owner = math.ceil(home_g/1000)
reserve('shell ivory','g',n_owner,1000,home_g,n_owner*price,petg_src,'Historical PETG Pro demand at comparison price only.')
n_color = sum(math.ceil(g/1000) for g in colors.values()) + n_owner
table('stock', 'lot unit count units_per_lot reserved balance cash_usd burned_usd residual_usd reference note',stock)

# Keep L10-F direct wages, burden and equipment separate. Audio uses a single paid rate.
process = []
for key, r in batch.items():
    process.append([key]+[float(r[k]) for k in ('priced_stock_USD','equipment_h','labor_h',
                    'equipment_USD','labor_USD','labor_burden_USD')]+[0,r['gap']])
review_m = round(total(review_groups,'machine_h'),2)
review_usd = price + review_m + round(136/60 * 28.25 * 1.35 + 1e-9,2)
same(review_usd,161.17)  # joint rounding supersedes separate fractional stock
process.append(['Review PETG',price,total(review_groups,'machine_h'),136/60,review_m,
                review_usd-review_m-price,0,0,'Paid time includes 35% burden. Shared third spool.'])
for r in audio:
    guard = 27 if r['line_id']=='S-AD_Speaker_guard' else 0
    m, h = float(r['machine_min'])/60, float(r['labor_min'])/60
    process.append([r['line_id'],float(r['allow_usd'])-guard+
                   (float(r['purchase_usd']) if r['route']=='STOCK' else 0),
                   m,h,m*float(r['machine_usd_h']),h*float(r['labor_usd_h']),0,guard,r['note']])
table('process','batch raw_usd machine_h paid_h machine_usd labor_usd extra_burden_usd external_usd gap',process)
lots = spend+audio_buys
raw,machines,labor,eq,direct,burden,external = [sum(x[i] for x in process) for i in range(1,8)]
published = spend+total(batch.values(),'partial_USD')+review_usd+total(audio,'plan_usd')
same(published,9560.2162)
same(lots+raw+eq+direct+burden+external,published,.001)
basket = sum(x[6] for x in stock if x[0].startswith('NOX-') and 'alone' not in x[0])
assert basket >= 180
savings = float(batch['plate']['unit_USD'])+float(batch['bar']['unit_USD'])+71.56-basket
hour = 28.25*1.35
old_h = sum(x[5] for x in panels)/18
old_paid = 3/19*4/yield_ok + total(skin,'proxy_g')*1.25/yield_ok/18*.04 + 6*8/60
touch = 20/60+9*8/60+home_h*.04
revised = raw-savings+(n_color-3)*price-.45
cases = []
def case(name,material,shop_m=0,shop_h=0,owner=False):
    cash = .25*home_h if owner else 0
    paid = direct+burden+shop_h*hour
    gross = lots+material+eq+shop_m+paid+external+cash
    cases.append([name,lots,material,machines+shop_m,labor+shop_h,eq+shop_m,paid,external,
                  home_h if owner else 0,touch if owner else 0,cash,gross,round(published-gross,4) or 0])
case('L10-F pooled',raw)
case('L10-F separate audio minimum',raw+117.04)
case('Matched cuts pooled',raw-savings)
case('Separated colors paid',revised,home_h-old_h,touch-old_paid)
case('Separated colors owner',revised,-old_h,-old_paid,True)
case('Owner with spare spool',revised+price,-old_h,-old_paid,True)
table('scenarios','case whole_buys_usd raw_and_allowances_usd paid_machine_h paid_labor_h paid_machine_usd paid_labor_loaded_usd external_usd owner_machine_h owner_active_h owner_cost_usd partial_usd saving_to_baseline_usd',cases)

# Independent alternatives. Do not aggregate with baseline.
options = []
for key, sign in [('F3',-1),('K10',1),('K05',1)]:
    r = batches[key]
    options.append(['K10 replaces F3',key]+[sign*float(r[k]) for k in ('priced_stock_USD','equipment_h','labor_h',
                    'equipment_USD')]+[sign*(float(r['labor_USD'])+float(r['labor_burden_USD'])),0,sign*float(r['partial_USD']),r['reference']])
for side in ('1','2'):
    pcba = [x for x in read('service-sensitivity.csv') if x['sides']==side]
    service = total(pcba,'subtotal_USD')
    options.append(['PCBA '+side+' side','E-PCBA',0,0,0,0,0,service,service,pcba[0]['source']])
survey = read('survey-delta.csv')
changes = read('design/change.csv')
listed = total([x for x in survey if x['scope']=='Vehicle' and x['extended_price']!='TBD'],'extended_price')
same(listed,74.90)
def surveyrow(name,stock,m,h,rate,link):
    options.append(['Survey gross',name,stock,m,h,rate*m,h*hour,0,stock+rate*m+h*hour,link])
surveyrow('Listed purchases',listed,0,0,0,'../../l10/survey-delta.csv')
assert tail>=50 and 272<=304.8
surveyrow('SN01 remnant',0,1/.90,.75+.80/.90+.25,45,plate_url)
def extents(x):
    box = list(map(float,x['bounds'].split()))
    return sorted(round(box[i+3]-box[i],4) for i in range(3))
turned = [extents(x) for x in changes if x['line'] in ('SN03','SN04','SN07')]
need = sum(sum(d)-28+6 for d in turned)
same(need,376)
assert need<457.2
surveyrow('SN03 SN04 SN07',4.52,8/6/.90,1.5+8/6/.90,35,nox+'6061-t6511-round-bar-0-75x12-inch')
plate5 = nox+'6061-t651-plate-5x12x12-inch?compliance=dfars'
assert 160+88<=304.8 and 248<=304.8
for line,width,length in [('SN18',160,248),('SN19',88,192)]:
    part, = [x for x in changes if x['line']==line]
    assert all(d<=cap for d,cap in zip(extents(part),sorted([127,width,length])))
    removal = width*length*127-float(part['volume_mm3'])
    machine = (removal/600000+1)/.90
    surveyrow(line,839.24 if line=='SN18' else 0,machine,3+.8*machine+1,45,plate5)
for color in ['orange','ivory','navy']:
    rows = [x for x in changes if x['material']=='petg' and x['color']==color]
    grams = total(rows,'volume_mm3')*.00127*1.25/yield_ok
    extra = math.ceil((colors[color]+grams)/1000)-math.ceil(colors[color]/1000)
    surveyrow(rows[0]['line']+' '+color+' %.2f g'%grams,price*extra,grams/18,
              20/60+len(rows)*8/60+.04*grams/18,1,petg_src)
table('options','alternative item stock_usd machine_h labor_h machine_usd loaded_usd service_usd partial_usd reference',options)
for name,data in outputs.items():
    path = HERE/name
    if args.write:
        path.write_bytes(data.encode())
    assert path.read_bytes()==data.encode(), name
print(DATE, 'Verified',len(outputs),'tables. USD partials, no release.')
for row in cases:
    print(row[0],round(row[-2],2))
for option in sorted({x[0] for x in options}):
    print(option,round(sum(x[-2] for x in options if x[0]==option),4))
