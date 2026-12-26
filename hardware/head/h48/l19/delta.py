"""Increment only. USD, EUR as displayed and EUR ex VAT remain separate."""
from decimal import Decimal as D
import csv
def rows(n):return list(csv.DictReader(open(n+'.csv')))
arr=[]
def part(stem,detail,ref,count,cost,source,basis='USD',flag='study',unit='each',status='reference'):
    for variant,ledger in [('W','installed'),('C','G41-installed')]:
        n=count[variant=='C'] if type(count)==tuple else count
        if n==0:continue
        ids=[r['id']for r in rows(ledger)if stem and r['id'].startswith(stem)]
        if ids:assert len(ids)==n,(stem,len(ids),n)
        qty=1 if unit!='each' else n
        arr.append(dict(variant=variant,description=detail,part=ref,geometry_units=n,order_units=qty,unit=unit,price_type=status,price_basis=basis,unit_cost=cost,subtotal=round(D(cost)*qty,2)if cost!='TBD'else 'TBD',basis_date_UTC='2026-12-26',source=source,check=flag,mapped=' '.join(ids),release=0))
o='https://www.onlinemetals.com/en/buy/aluminum/'
h='https://boltdepot.com/Product-Details?product='
part(('strap_','seat_'),'2 seats 176 + 4 lower straps 16 mm','6061-T6511 0.5x2 inch 1168',6,'35.75',o+'0-5-x-2-aluminum-rectangle-bar-6061-t6511-extruded/pid/1168',unit='24 inch bar',flag='W seats plain, C notched. Check cut loss and squaring.')
part(('stay_-','stay_1'),'4 stays 103 mm','6061-T6511 0.5 square 1113',4,'9.12',o+'0-5-aluminum-square-bar-6061-t6511-extruded/pid/1113',unit='24 inch bar')
part('under_','lower shoes W 76.2 C 95.25 mm','6061-T6511 0.5x3 1170',2,'26.69',o+'0-5-x-3-aluminum-rectangle-bar-6061-t6511-extruded/pid/1170',unit='12 inch bar')
part('block_','upper shoes 76.2 mm','6061-T6511 1x3 1187',2,'48.93',o+'1-x-3-aluminum-rectangle-bar-6061-t6511-extruded/pid/1187',unit='12 inch bar')
for stem,desc,n,p,i in [('yoke_M5','socket M5x45',8,'0.26','6528'),('stay_M5','socket M5x20',4,'0.15','6523'),(('stop_M4','crown_M4'),'flat M4x12',(8,4),'0.17','13259'),('shoe_M5','socket M5x60',8,'0.45','6531')]:
    part(stem,desc,'Bolt Depot '+i,n,p,h+i,flag='Verify actual head, grip, tapped ends, thread class, material and locking before selection')
part('keeper_','25.4 x 3.175 formed keeper','bendable stock temper TBD',(2,0),'TBD','model.py',status='estimate open',flag='6061 density proxy only. Verify bend coupon, return, stop and cap')
part('MT_BR','450 mm wall bracket','Hilti 2271440',(2,0),'666.00','https://www.hilti.com/c/CLS_MODULAR_SUPPORT_SYSTEM/CLS_BRACKETS_MSS/r12283666?itemCode=2271440',unit='16 pc box',flag='14 spare. Two installed allocate 83.25 if lot shared. No assumption of partial sale.')
part('AMF','jack 6401-70','AMF 75788',2,'68.50','https://www.vachri-tools.com/en/richt-und-stutzelemente/19059-amf-6401-70-alu-schraubbock-4020772075781.html',basis='EUR as displayed')
part('AMF','replacement bottom 6442G-M10','AMF 562125',2,'33.40','https://www.toolteam.com/en-GB/amf-centering-plate-with-thread-6442g-m10-562125-t-463175-4020772023027',basis='EUR ex VAT',flag='Business seller only. Nested in jack geometry. Drawing revision and assembled height open')
for desc,ref,n in [('new crown machining and stock','L_crown_plate',1),('internal collar relief and new probe check','N9_fixed',4),('base and lateral containment, positive keys, anchors and locking','site engineer',1),('machining, inspection, support and proof','machine shop',1)]:
    part(None,desc,ref,n,'TBD','README.md',basis='TBD',unit='lot',status='open')
with open('delta.csv','w')as f:
    w=csv.DictWriter(f,list(arr[0]),lineterminator='\n');w.writeheader();w.writerows(arr)
for opt,ledger in [('W','installed'),('C','G41-installed')]:
    S=[a for a in arr if a['variant']==opt]
    assert {r['id']for r in rows(ledger)}==set(' '.join(a['mapped']for a in S).split())
    print(opt,len(S),[(t,sum(r['subtotal']for r in S if r['price_basis']==t and r['subtotal']!='TBD'))for t in ['USD','EUR as displayed','EUR ex VAT']])
