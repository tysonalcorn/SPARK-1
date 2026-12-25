"""Bench-only sourcing comparison, 26 columns. Explicitly excluded from vehicle rollups."""
import csv
from pathlib import Path
D=Path(__file__).resolve().parent
keys='line_id,system,item,part_reference,quantity,unit,make_buy,status,basis_or_open_issue,evidence,currency,unit_price,extended_price,reference_date,scope,cost_basis,order_count,order_unit,pieces_per_order_unit,cad_records,prior_line,cost_disposition,procurement_id,price_action,cost_reason,related_lines'.split(',')
with (D/'register.csv').open()as file:
    register=list(csv.DictReader(file))
lines=[]
def add(tag,batch,desc,pn,price,url,note,source='',unit='stock'):
    q=sum(t['batch']==batch for t in register)
    count=q if unit=='ea' else 1
    stock=unit=='stock'
    code='L11-J'+tag
    row=[code,'Workshop',desc,pn,q if q else 'TBD','ea' if q else 'lot',
         'Stock + machine' if stock else 'Buy' if price else 'Review','Hold',note,url,
         'USD' if price else '',price or 'TBD',f'{count*price:.2f}' if price else 'TBD',
         '2026-12-25' if price else 'TBD','Fixture','Stock' if stock else 'Catalog' if price else 'TBD',
         count if price else 'TBD',unit,q if stock else 1 if price else 'TBD',q,source,
         'EXCLUDED',code,'hold_separate','Fixture only. No vehicle price credit.',source]
    assert len(row)==len(keys)
    lines.append(row)
add('01','M5','M5 x 16 button anchor','80/20 11-5316',.60,'https://8020.net/11-5316.html',
    'Bench comparison for six lower screws. Grade, bearing and actual recess depth TBD. No FR-019 reuse.','S30-N02','ea')
add('02','M8','M8 x 25 underside screw','Fastenal 39588',.52,'https://www.fastenal.com/product/details/39588',
    'Class 12.9 full thread AF6 gauge. Resolve head bearing, drive depth and preload.',unit='ea')
add('03','solid','Primary backing blocks','Online Metals MP-00002468',134.18,
    'https://www.onlinemetals.com/en/buy/alloy-steel/2-500-alloy-steel-round-bar-4140-hot-rolled-heat-treated/pid/mp-00002468',
    '2.5 x 12 inch 4140 HT round comparator. Four 40 x 40 x 48 blocks including pilots.')
add('04','jaw','Secondary capture blocks','Online Metals MP-00002399',258.88,
    'https://www.onlinemetals.com/en/buy/alloy-steel/3-500-alloy-steel-round-bar-4140-hot-rolled-heat-treated/pid/mp-00002399',
    '3.5 x 12 inch 4140 HT round comparator. Two shorter and two longer cuts. Root relief, forming and tool access TBD.')
add('05','strip','Reaction strips','Online Metals 1250',285.05,
    'https://www.onlinemetals.com/en/buy/aluminum/0-5-aluminum-plate-6061-t651/pid/1250',
    '6061 T651 0.5 x 12 x 24 inch plate. Flatness and split support requirements TBD.')
add('06','none','Independent receiver beds, hold-downs and transfer cradle','Host interface TBD',0,
    'README.md','Eight open mounting holes. Require positive alignment, reaction and separate transfer support before any work.',unit='lot')
assert sum(r[19] for r in lines)==34
assert abs(sum(float(r[12]) for r in lines[:5])-690.03)<.001
with (D/'BOM.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(keys)
    w.writerows(lines)
