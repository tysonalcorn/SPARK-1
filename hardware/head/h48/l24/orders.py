from core import *
def rows(n):return list(csv.DictReader(open(n+'.csv')))
D={x['id']:x for x in rows('core24')+rows('shield')}
old={x['id']:x for x in rows('L23-mass')}
ops=[];covered=[]
def lot(title,source,order,basis,pattern=(),price=None,qty=None,make='shop',retire=()):
 keys=[k for k in D if k.startswith(pattern)]if pattern else []
 covered.extend(keys)
 ops.append(dict(item=title,decision=make,count=len(keys)if keys else qty,unit='piece',stock=order,lot_USD='TBD' if price is None else price,date='2026-12-26',grams=round(sum(float(D[k]['grams'])for k in keys),6)if keys else'TBD',geometry='|'.join(keys)or'none',supersedes='|'.join(retire),source=source,note=basis,canonical='EXCLUDED',release=0))
def prior(p):return [k for k in old if k.startswith(p)]
lot('PETG guard','plates.csv','pool with existing filament','255.16 g support/brim inclusive. 306.2 g at 20% extra. Do not count solid density as deposition.',('J24_door','J24_plinth'),make='print study',retire=prior('J23_shell'))
lot('Stepped aluminum stays','shield.step','one lot','Check flats, pocket and threads. Four orientations use the same stock.','J24_boss',retire=prior('J23_boss'))
lot('2800-0004-0014','https://www.gobilda.com/m4-x-0-7mm-zinc-plated-socket-head-screw-14mm-length/','25 pack shared','16 installed at catalog 2.1 g, 9 unused. L23 pack already covers all. Grade and independent retention TBD.','J24_M4_',3.69,make='price comparison',retire=prior(('J23_high','J23_low')))
lot('2800-0004-0018','https://www.gobilda.com/m4-x-0-7mm-zinc-plated-socket-head-screw-18mm-length-25-pack/','25 pack','6 installed at catalog 2.4 g, 19 unused. Qualify grade, preload and short lower tapped stack.','case_M4_',3.89,make='price comparison',retire=prior('case_M4'))
lot('ISO 4762 M4x12 class 8.8','BRAKE.md','3 screws','Use brake manufacturer specification. Old case screws have no verified rating.','K24_brake_',make='spec hold')
lot('ISO 4762 M2x10','core24.step','4 screws','Narrow annulus, proof and locking open.','K24_bridge_',make='spec hold',retire=prior('driver_M3'))
lot('SL 50009A00-0001 with 40 H7 press hub','https://www.kendrion.com/en/productfinder/group/product/brakes/sl-50009a00-0001','one matched kit','Single kit including hub, steel hub volume counted separately for mass uncertainty only. Order drawing and factory conditioning required.','K24_SL09_',make='quote only')
ops[-1].update(count=1,unit='assembly')
lot('34 70125C02','BRAKE.md','one optional','Hypothetical reduced holding voltage selection. Remote thermal and package open.',qty=1,make='alternative only')
for k,n,x in [('K24_backplate','Brake carrier','Conductive Al >=100 HB with brake rear mount and exit clearance.'),('Y_plate','Chassis yoke','M4 head scallops. Keep exact six body axes.'),('rotor','Steel spindle','Shaft s6 and conditioning permit required.'),('housing','Stator carrier','Higher port. Thermal and magnetic isolation open.'),('inner_clamp','Hooked rotor clamp','Retained by eight inherited M4.'),('outer_clamp','Annular ridge and upper stop','Retained by eight inherited M3.'),('crown','Revised drive crown','Vehicle only. Table retains old plate.'),('rotary_driver','Shortened driver','Bridge and anti-twist fit still conditional.')]:
 lot(n,'core24.step','1 custom',x,k,retire=[k]if k in old else [])
lot('TBM2G09413A','BRAKE.md','existing motor lot','Repositioned 16.5 mm, no repeat order. Torque and heat gate open.','TBM',make='reposition',retire=prior('TBM'))
lot('ME2131-S09','https://www.moflon.com/pdf/me2131.pdf','existing reserve','Route gauges in route24.step. Nine 5 A contacts and GbE subject to exact option, DC, EMI and lifetime qualification.',qty=1,make='retain inquiry')
lot('Independent restraint channel','BRAKE.md','unresolved','Allowance only. No qualified purchased component, foundation or tested interface.',qty='TBD',make='hold')
assert len(covered)==len(D)==len(set(covered))
save('orders',ops)
print(len(ops),len(covered))
