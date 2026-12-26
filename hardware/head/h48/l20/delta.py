"""Reviewed engineering references only. No transfer to the procurement register."""
from decimal import Decimal as D,ROUND_HALF_UP
import csv
from pathlib import Path
parts={r['id']for r in csv.DictReader(open('mass.csv'))}
o='https://www.onlinemetals.com/en/buy/aluminum/'
b='https://boltdepot.com/Product-Details?product='
r=[]
def line(scope,part,q,n,unit,price,url,note,prefix=None):
    items=sorted(k for k in parts if prefix and k.startswith(prefix))
    if prefix:assert len(items)==q,(part,items)
    cost=(D(str(price))*n).quantize(D('.01'),rounding=ROUND_HALF_UP) if price!=None else 'TBD'
    r.append(dict(scope=scope,part=part,pieces=q,order_qty=n,unit=unit,USD=price or 'TBD',subtotal_USD=cost,reference_checked_UTC='2026-12-26',reference=url,note=note,occurrences=' | '.join(items),release=0))
line('neck','IKO CRBF5515ATUU',1,1,'each',1081.13,'https://www.qualitybearingsonline.com/crbf5515atuu-iko-mounted-holed-sealed-crossed-roller-bearing/','US site. Verify sealed ATUU suffix.','CRBF')
line('neck','Tecnotion QTR-A-160-25 N',1,1,'each',None,'https://www.tecnotion.com/wp-content/uploads/2025/11/QTR160_Specsheet_EN_2.4.pdf','quote and thermal approval missing','QTR')
line('neck','6061-T6511 5/8 x 3 in #12745',2,1,'12 inch bar',32.60,o+'0-625-x-3-aluminum-rectangle-bar-6061-t6511-extruded/pid/12745','2 x 86 mm plus losses. Milling excluded.','lower_bar')
line('neck','Custom base, output cap, carrier and frame',4,1,'finished lot',None,'parts.step','separate matched machining and inspection estimate needed',('base','rotor_hub','stator_seat','output_cap'))
line('shared','New crown',1,1,'machined disc',None,'parts.step','one per configuration, do not duplicate','crown')
line('guard','6061-T6511 0.5 x 2 in #1168',6,1,'24 inch bar',35.75,o+'0-5-x-2-aluminum-rectangle-bar-6061-t6511-extruded/pid/1168','two 176 and four 16 cuts. Reuse matching stock if available.',('seat_','strap_'))
line('guard','6061-T6511 half inch square #1113',4,1,'24 inch bar',9.12,o+'0-5-aluminum-square-bar-6061-t6511-extruded/pid/1113','four 92 mm cuts',('stay_-','stay_1'))
line('guard','Relieved N9 shell quadrants',4,1,'lot',None,'parts.step','geometry verification only')
line('gauge','6061-T6511 1 x 1.5 in #1185',2,1,'24 inch bar',58.12,o+'1-x-1-5-aluminum-rectangle-bar-6061-t6511-extruded/pid/1185','two 254 mm blanks, no tolerance credit','rail_drive')
line('gauge','6061-T6511 1 inch square #1116',2,1,'24 inch bar',34.24,o+'1-aluminum-square-bar-6061-t6511-extruded/pid/1116','two 254 mm lengths milled to 20 square','rail_guard')
line('gauge','6061-T6511 1.25 inch square #1117',8,1,'24 inch bar',55.76,o+'1-25-aluminum-square-bar-6061-t6511-extruded/pid/1117','four 47 and four 25 blanks milled to 30 square','riser_')
line('gauge','ASMC 0000-108768 6 x 20 DIN 6325',2,25,'each',.5794,'https://www.asmc.net/m6-x-20-mm-din-6325-dowel-pin-hardened-and-ground-alloy-steel-bright-finish/','minimum 25 pieces. Pins require actual fits.','locator')
line('gauge','foundation boundary',1,1,'site',None,'SERVICE.md','external support unqualified','site_boundary')
for scope,k,s,n,p,i in [('neck','lower_M5','M5x45',8,.26,6528),('neck',('inner_M5','outer_M5','case_M5'),'M5x20',24,.15,6523),('neck','cap_M4','M4x20',8,.14,6510),('shared','mount_M4','flat M4x12',6,.17,13259),('guard','stay_M5','M5x20',4,.15,6523),('guard','yoke_M5','M5x45',8,.26,6528),('gauge','bench_M8_guard','M8x60',4,.56,6569),('gauge','bench_M8_drive','M8x80',4,.98,6573)]:
    line(scope,'Bolt Depot '+s+' #'+str(i),n,n,'each',p,b+str(i),'head, tolerances, material and locking to verify',k)
line('dock','SCHUNK CMS 063-K 1545316',1,1,'each',1120,'https://www.tiendaschunk.com/en/shop/1545316-cms-063-k-new-1049772','historical USD listing')
line('dock','SCHUNK CMS 063-A 1545318',1,1,'each',642,'https://www.tiendaschunk.com/en/shop/page/102','historical USD listing, stock zero in captured offer')
line('dock','Custom piloted disc',1,1,'finished',None,'adapter.step','machined and measured supplier interface')
line('dock','Master/tool mounting and location kit',1,1,'set',None,'SERVICE.md','eight axis gauges and one pin are not purchase specifications')
line('dock','Qualified ISO support and containment',1,1,'site',None,'SERVICE.md','host anchor, tooling, support and test excluded')
line('future','Senring EH1256-01-0410',1,1,'each',None,'https://www.senring.com/ethernet-slip-rings/single-channel-rj45/eh1256-01.html','no mount or lead release')
line('future','Brake, encoder, hard cutoff, hold and guarding',1,1,'set',None,'SERVICE.md','sizing and sourcing open')
line('rejected','IKO CRBF3515ATUU',1,1,'each',898.38,'https://www.qualitybearingsonline.com/iko/crossed-roller-bearings','older alternative, no addition')
line('rejected','DESTACO 323-R opposing pull latches',2,2,'each',34.19,'https://kinequip.com/products/destaco-323-r-pull-action-latch-clamp/','holding force only')
with open('delta.csv','w')as f:
    w=csv.DictWriter(f,list(r[0]),lineterminator='\n');w.writeheader();w.writerows(r)
m=[i for a in r if a['occurrences']for i in a['occurrences'].split(' | ')]
assert len(m)==len(set(m))==len(parts)==100
for scope in sorted(set(x['scope']for x in r)):
    print(scope,sum(x['subtotal_USD']for x in r if x['scope']==scope and x['subtotal_USD']!='TBD'))
