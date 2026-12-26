"""Incremental references only, one order per configuration. No procurement or cut release."""
import csv
from decimal import Decimal
from pathlib import Path
def save(n,x):
    with open(n+'.csv','w')as f:
        w=csv.DictWriter(f,list(x[0]),lineterminator='\n');w.writeheader();w.writerows(x)
A={r['id']:r for r in csv.DictReader(open('mass.csv'))}
q=[];used=set()
def entry(scope,match,name,kind='make',price='TBD',src='SERVICE.md',comment='Design only',unit='USD',order=None):
    keys=list(match) if isinstance(match,tuple) and all(k in A for k in match) else ([match] if match in A else [k for k in A if k.startswith(match)]if match else [])
    if match:assert keys and used.isdisjoint(keys),name
    used.update(keys)
    gram=round(sum(float(A[k]['grams'])for k in keys),5) if keys else 'TBD'
    num=order if order else len(keys)or'TBD'
    ext='TBD'if price=='TBD'else str(Decimal(price)*num)
    q.append(dict(configuration=scope,kind=kind,item=name,install_count=len(keys)or num,order_qty=num if kind not in ['carry','make']else 'TBD',unit='each'if kind in ['stock','reference']else 'designed pieces',currency=unit,unit_price=price,extended=ext,reference_UTC='2026-12-26',grams_mapped=gram,link=src,note=comment,features=' | '.join(keys),release=0))
def bolt(scope,match,name,code,price):
    entry(scope,match,name+' #'+str(code),'stock',price,'https://boltdepot.com/Product-Details?product='+str(code),'Catalog reference only. Inspect dimensions and full threads.')
entry('shared','split','Split 23.6 ID resilient liner')
bolt('shared','mount_M4','M4x12 flat class 12.9',13259,'0.17')
bolt('shared','stay_M5','M5x20 SHCS class 12.9',6523,'0.15')
entry('vehicle','Y_plate','Webbed plate 6061 168x272x12.7')
entry('vehicle','fork_M3','M3x10 M310D912-12','stock','0.06','https://www.uturnfasteners.com/m3-0-50-x-10-mm-socket-head-cap-screw-din-912-12-9-alloy-steel-thermal-black-oxide-ft/')
entry('vehicle','fork','Offset antirotation fork, integral pin')
bolt('vehicle',('driver_M3','outer_M3'),'M3x12 SHCS class 12.9',13637,'0.12')
bolt('vehicle','case_M4','M4x12 SHCS class 12.9',6507,'0.13')
bolt('vehicle','inner_M4','M4x14 SHCS class 12.9',6508,'0.13')
for k,n in [('housing','Motor housing and race seat'),('rotor','Spool and inner seat'),('inner_clamp','Inner clamp'),('outer_clamp','Outer clamp'),('rotary_driver','Drive shaft and bridge')]:entry('vehicle',k,n)
entry('vehicle','CRBS808VUU','IKO CRBS808VUU S050488223','reference','3599900','https://www.monotaro.id/s050488223.html','Indonesia regional listing. Full-complement version.','IDR')
entry('vehicle','TBM2G09413A','Kollmorgen TBM2G-09413A-NNAA-00','reference','754.13','https://shop.oxni.ch/de/shop/motoren/ddr/tbm/TBM2G-09413A-NNAA-00','Base winding price excludes VAT. No integrated temperature feedback assumed. Rated sensor option TBD.','CHF')
entry('vehicle',None,'MOFLON ME2131-S09 rotary feed','hold','TBD','https://www.moflon.com/pdf/me2131.pdf','Dimensional reservation only. Associated BREP and wires carry no assigned installed mass.',order=1)
entry('vehicle',None,'Per-axis encoder, fail-safe independent restraint, thermal mounting and protection, feed loom','hold')
entry('vehicle',tuple(k for k in A if '-U24_neck'in k),'S43 M5 post heads','carry')
entry('bench','T_plate','Bench plate 6061 168x272x12.7')
entry('bench','T_cap','Upper Ø134 x 10 retainer')
entry('bench','spacer_','Ø14 x 97.7, tapped both ends')
entry('bench','cable_','Two-piece electrical saddle')
bolt('bench','saddle_M3','M3x25 SHCS class 12.9',13640,'0.13')
bolt('bench',('foot_M4','upper_M4'),'M4x16 SHCS class 12.9',6509,'0.13')
entry('bench','bench_M6','M6x18 M618D912-12','stock','0.09','https://www.uturnfasteners.com/m6-1-00-x-18-mm-socket-head-cap-screw-din-912-12-9-alloy-steel-thermal-black-oxide-ft/')
entry('bench','grid','Edmund Optics #54-638','reference','212.00','https://www.edmundoptics.com/p/300mm-x-300mm-breadboard/11309','L21 positioning plate price reference. No rated working load.')
bolt('bench','site_M6','M6x22 A4 site example',24898,'0.47')
entry('bench',None,'Foundation, independent capture, positive strain relief and terminations','hold')
other=tuple(k for k in A if k not in used)
assert all(A[k]['scope']=='common'for k in other)
entry('shared',other,'L21 unchanged family including stationary guards, gimbal, LED and mast details','carry','TBD','L21-mass.csv','Preserve earlier item map. Count never implies purchase quantity.')
assert set(A)==used
save('delta',q)
for g in ['shared','vehicle','bench']:
 print(g,len(q),sum(Decimal(r['extended'])for r in q if r['configuration']==g and r['currency']=='USD' and r['extended']!='TBD'))
