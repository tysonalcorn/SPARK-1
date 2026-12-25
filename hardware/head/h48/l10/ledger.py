"""Generate only proposed incremental register rows. No mutation of the reference."""
from pathlib import Path
import csv,sys,hashlib
from decimal import Decimal as Money
from collections import Counter
here=Path(__file__).resolve().parent
base=Path(sys.argv[1])
assert hashlib.sha256(base.read_bytes()).hexdigest()=='e4e2b4c2443b7e2591563097348b3f8d2cd4b88d04e4a97ec692130f59ad3a5c'
root={r['line_id']:r for r in csv.DictReader(base.open())}
header=list(next(iter(root.values())))
native=list(csv.DictReader((here/'design/change.csv').open()))
counts=Counter(r['line']for r in native)
assert len(root)==712 and len(header)==21
path='hardware/head/h48/l10/'
fast={
  "6387": [
    "https://boltdepot.com/Product-Details?product=6387",
    "0.15"
  ],
  "6506": [
    "https://boltdepot.com/Product-Details?product=6506",
    "0.12"
  ],
  "6509": [
    "https://boltdepot.com/BrowseList?Associated=&F_Diameter=4mm&F_Drive_type=Allen&F_Length=16mm&Units=Metric",
    "0.13"
  ],
  "6524": [
    "https://boltdepot.com/Product-Details?product=6524",
    "0.15"
  ],
  "6526": [
    "https://boltdepot.com/Product-Details?Category=Socket_screws&Drive_type=Allen&F_Drive_size=4mm&F_Finish=Black_oxide&F_Grade=Class_12.9&F_Length=35mm&Head_style=Socket_cap&Knurled=&Material=Alloy_steel&Plating=&Units=Metric",
    "0.21"
  ],
  "13330": [
    "https://boltdepot.com/Product-Details?Associated=&Category=Socket_screws&F_Diameter=2.5mm&F_Drive_type=Allen&F_Finish=Black_oxide&F_Grade=Class_12.9&F_Length=8mm&F_Material=Alloy_steel&F_Thread_pitch=0.45mm&Head_style=Socket_cap&Knurled=&Plating=&Units=Metric",
    "0.20"
  ]
}
records=[]


def add(n,name,part,notes,prior='',buy='Fabricate',price='',link='',scope='Vehicle',qty=None,unit='ea',status='Hold'):
    key='SN%02d'%n
    if qty is None:qty=counts[key]
    assert qty and all(i in root for i in prior.split('|') if i)
    if price:
        cost=['USD',price,str(Money(price)*qty),'2026-12-25 snapshot',scope,'LIST',qty,unit,1]
    else:cost=['','TBD','TBD','TBD',scope,'TBD','TBD','TBD','TBD']
    row=['L10-'+key,'Survey',name,part,qty,unit,buy,status,notes,link or path+'design/change.csv',*cost,counts[key],prior]
    records.append(dict(zip(header,row,strict=True)))


def stud(n,position,sku,d,notes,old=''):
    url,each=fast[str(sku)]
    stock='18-8 A2'if sku==6387 else 'black oxide 12.9'
    add(n,position,f'Bolt Depot {sku} socket cap {d} {stock}',notes,old,'Buy',each,url)


add(1,'Post bridge','Bridge 268 × 46 × 7','Machined aluminum. Verify slot and backing fit before skin closure.')
add(2,'Front insertion nuts','80/20 14122 M5 × 0.8','Four additional stations. No reuse of frame, tray or computer allocations.',buy='Buy',price='0.37',link='https://8020.net/14122.html')
add(3,'Port bridge spacer','14 OD × 5.6 ID × 23','Two body +Y, Z658 and 684. Hard seats.')
add(4,'Starboard bridge spacer','14 OD × 5.6 ID × 13','Two body −Y, Z658 and 684. Hard seats.')
stud(5,'Port slot screws',6526,'M5 × 0.8 × 35','Five projection from extrusion face. Verify lip clearance.')
stud(6,'Starboard slot screws',6524,'M5 × 0.8 × 25','Five projection from extrusion face. Verify tip clearance.')
add(7,'Front standoffs','14 OD × 64, M4 tapped both ends','Four aluminum standoffs. Check cut depth, grip and tool access.')
stud(8,'Rear bridge to front posts',6509,'M4 × 0.7 × 16','Four inner stations. Nominal penetration 9.')
stud(9,'Front carrier to front posts',6509,'M4 × 0.7 × 16','Four outer stations. Nominal penetration 10.')
add(10,'Depth location change','82635DSD455 / 999WCT','Carry the same one. Front-facing at −10 deg elevation. Retain canonical price once.','SENS-01','Reuse',link=path+'source/depth.md',scope='Reposition')
stud(11,'D455 rear screws',6506,'M4 × 0.7 × 10','Two at 95 pitch. Grip 7, max intrusion 4. Replaces two bare cap gauges.','S-IO14_S_camheadL')
add(12,'Opaque depth service cover','Cover with two integral sleeves','One orange cap. Verify darkness, isolation and actual-live witness. No capture authority.','S-IO14_S_shutter','Print candidate')
stud(13,'Cover fasteners',6387,'M3 × 0.5 × 40','Two. Resolve thread extent, clamp creep and captive hardware.')
stud(14,'Rear yoke to existing standoffs',6509,'M4 × 0.7 × 16','Four rear stations. Verify tapped post.','S-IO14_S_head0')
stud(15,'Scanner underside fasteners',13330,'M2.5 × 0.45 × 8','Four per C1 on 43 square. Nominal 3 into case. Reject above 4.')
add(16,'Additional front scanner kit','DFRobot DFR1138 RPLIDAR C1','One incremental kit only. Confirm C1M1 revision, cable, adapter and startup before adoption.',buy='Buy',price='69.00',link='https://www.dfrobot.com/product-2803.html')
add(17,'Rear scanner position','C1M1 RB-Rpk-35','Carry the same one with original price once. Lowered. Confirm adapter separately.','SENS-02','Reuse',link=path+'source/lidar.md',scope='Reposition')
add(18,'Front carrier','Front 121 × 156 × 244','Machined aluminum. Single part includes angled seat. Finish, root radii, stiffness and stock cost open.')
add(19,'Rear carrier','Aft 115.4 × 84 × 188','Machined aluminum. Existing rear posts and seat hardware remain.','S-IO14_S_yoke')
add(20,'Skin and trim reliefs','16 distinct replacement occurrences','Use exact substitutions in design/change.csv. Keep two unchanged lips and one unchanged slot per side. No double count of panels.','S-T8_U1_front_L|S-T8_U1_front_R|S-IO14_S_skin_L|S-IO14_S_skin_R|S-S9_dark0|S-S9_slot0_0|S-S9_slot1_0|S-S9_lip0_0|S-S9_lip1_0','Print candidate')
add(21,'Second stationary scanner loom','Separate protected fixed power and data','Additional branch only. Included adapter and cord excluded from new cost. No parallel VBUS. Reconcile EE assignment.','SENS-04','Buy',link=path+'source/lidar.md',qty=1,unit='set')
add(22,'Locking D455 cord','Newnex U3S1A01C12-020','Pending locks and bend fit. Alternative to historical cable and supplied cord, select only one.','E-A5','Buy',link='https://newnex.com/documents/drawings/U3S1A01C12-020.PDF',scope='Alternative',qty=1)
add(23,'Carrier independent catch and cable retainers','TBD','One per carrier. Not modeled. Require load rating, isolation, non-occlusion and strain relief proof.',buy='TBD',link=path+'README.md',qty=2,unit='set')
assert sum(int(r['cad_records'])for r in records)==len(native)==63
with (here/'survey-delta.csv').open('w',newline='')as out:
    w=csv.DictWriter(out,fieldnames=header,lineterminator='\n')
    w.writeheader()
    w.writerows(records)
print('priced comparisons only',sum(Money(r['extended_price'])for r in records if r['currency']))
