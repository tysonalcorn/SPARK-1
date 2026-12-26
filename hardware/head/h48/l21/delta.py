"""Incremental review only. No procurement release or changes to the canonical map."""
from core import *
from decimal import Decimal
rows=[];used=set()
M={q['id']:q for q in csv.DictReader(open('mass.csv'))}
def row(group,part,count,order,unit,price,link,match=[],hold='geometry, supply and strength open'):
    assert not used.intersection(match)and (not match or len(match)==count)
    used.update(match)
    rows.append(dict(scope=group,part=part,installed=count,order=order,order_unit=unit,currency='USD',unit_reference=price,extended=str((Decimal(str(price))*order).quantize(Decimal('.01')))if price!='TBD'else 'TBD',checked_UTC='2026-12-26',source=link,review=hold,map=' | '.join(match),release=0))
bd='https://boltdepot.com/Product-Details?product='
al='https://www.onlinemetals.com/en/buy/aluminum/'
tbd='TBD'
def keys(*p):return [k for k in M if k.startswith(p)]
row('neck','IKO CRBF5515ATUU',1,1,'each','1081.13','https://www.qualitybearingsonline.com/crbf5515atuu-iko-mounted-holed-sealed-crossed-roller-bearing/',['CRBF5515ATUU'],'Retain L20 pricing reference once, suffix and mounting open')
row('neck','Tecnotion QTR-A-133-25 N',1,1,'set with leads',tbd,'https://www.tecnotion.com/wp-content/uploads/2025/11/QTR133_Specsheet_EN_2.4.pdf',['QTR_A_133_25N'],'Replaces 160 size. Controlled installation and retention omitted')
row('prospective cable','MOFLON ME2131-S09',1,1,'each',tbd,'https://www.moflon.com/pdf/me2131.pdf',hold='Replaces EH1256 proposal. Envelopes only. Verify lead and DC limits')
row('neck','#6866 6061-T6511 half x 1.75 in bar',2,1,'24 inch stock',15.61,al+'0-5-x-1-75-aluminum-rectangle-bar-6061-t6511-extruded/pid/6866',keys('spine'),'two 280 mm blanks. Reconfirm listed anomaly, 12 inch shown at $16.34. Nominal dimensions, no surfacing allowance')
row('neck operations','CNC two rail blanks',2,1,'pair',tbd,'parts.step',hold='Operations only on stock line above')
row('neck','Custom spindle, base, housing, cap and driver',5,1,'machined lot',tbd,'parts.step',['base','rotor_hub','stator_seat','output_cap','rotary_driver'],'No material, bonded assembly or finishing quote')
row('shared','Crown with 30 mm opening',1,1,'machined',tbd,'parts.step',['crown'],'Replacement for older Ø26 plate. No double count between modes')
row('neck','M5x18 #24895 A4 geometry comparator',6,6,'each',.31,bd+'24895',keys('tie_M5'),'Different alloy. Do not substitute without joint and corrosion approval')
row('neck','M5x20 #6523 class 12.9',22,22,'each',.15,bd+'6523',keys('outer_M5','case_M5')+[k for k in keys('inner_M5')if k[-1]not in'15'],'L20 price reference. Excludes four retained stays')
row('neck','M5x25 #6524 class 12.9',2,2,'each',.15,bd+'6524',['inner_M5_1','inner_M5_5'])
row('neck','M3x16 #13638 class 12.9',8,8,'each',.12,bd+'13638',keys('lid_M3'),'Ø5.68 max head vs Ø6.20 recess. Lower cone and torque unverified')
row('shared carry','M4x12 #13259 countersunk',6,6,'each',.17,bd+'13259',keys('mount_M4'),'Count once. Ø8.96 maximum head. Seat fit requires inspection')
row('bench','Edmund Optics #54-638 grid plate',1,1,'each',212,'https://www.edmundoptics.com/p/300mm-x-300mm-breadboard/11309',['grid_54638'],'Workholding only. No rated moment or independent restraint assumed')
row('bench','6061-T6511 #1171 half x 4 in bar',1,1,'12 inch stock',36.33,al+'0-5-x-4-aluminum-rectangle-bar-6061-t6511-extruded/pid/1171',['square'],'One nominal 101.6 mm cut. Surface allowance unverified')
row('bench','M6x16 #23104',4,4,'each',.19,bd+'23104',[q['id']for q in csv.DictReader(open('desk.csv'))if q['id'].startswith('plate_M6')],'Ø10.22 max head. Finish, locking and thread class open')
row('bench','M6x22 #24898 A4 reference',4,4,'each',.47,bd+'24898',[q['id']for q in csv.DictReader(open('desk.csv'))if q['id'].startswith('site_M6')],'Re-size to actual foundation. Unqualified alloy and engagement')
for group,name in [('bench','Adapter machining, through support and secondary restraint'),('neck','Brake and secondary retention, encoder, control, thermal solution'),('prospective cable','Floating antirotation stop, strain relief and protected terminations')]:
    row(group,name,'TBD',1,'unresolved lot',tbd,'SERVICE.md')
save('delta',rows)
omitted=[dict(id=k,role=r['group'],decision='in delta'if k in used else 'retained once with existing assembly',release=0)for k,r in M.items()]
assert sum(q['decision']=='in delta'for q in omitted)==54
save('map',omitted)
for g in ['bench','neck','shared carry']:print(g,sum(Decimal(r['extended'])for r in rows if r['scope']==g and r['extended']!='TBD'))
