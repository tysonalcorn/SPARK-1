"""Isolated comparisons only. No write into published procurement files."""
from pathlib import Path
import csv,hashlib
from decimal import Decimal as D,ROUND_HALF_UP
p=Path(__file__).resolve().parent
root=p.parents[1]
def read(path):return list(csv.DictReader(path.read_text().splitlines()))
for path,d in [('BOM.csv','5f50574148171629cc54b30f80777dc9c4de240417d5c4955c954813700c8107'),
               ('procurement/orders.csv','dd6ac40b3adf6be0aa82cfc37b8086a716e99d420e183e05d6c0d3387874868c'),
               ('procurement/allowances.csv','5fa7f01abf3e8abdc8e0439f04d6661d911db89b68f61509e86fad4c937f4099')]:
    assert hashlib.sha256((root/path).read_bytes()).hexdigest()==d
bom=read(root/'BOM.csv')
assert len(bom)==712 and len(read(root/'procurement/orders.csv'))==193
hold=[]
def add(k,label,part,n,why,make='Fabricate',src='revisionB.csv',scope='Fixture',
        prior='NEW',qty=None,unit='ea',cost=None,system='Power'):
    ident='G37-'+k
    url=src if src.startswith('https://')else 'studies/g37/results/'+src
    if not src.startswith('https://'):assert (root/url).exists()
    if cost is not None:
        qty=qty or n
        extended=(D(cost)*D(str(qty))).quantize(D('.01'),rounding=ROUND_HALF_UP)
    else:extended='TBD'
    hold.append([ident,system,label,part,n,unit,make,'Digital only',why,url,'USD'if cost else '',
       cost or 'TBD',extended,'2026-12-25' if cost else 'TBD',scope,'LIST'if cost else 'TBD',
       qty or 'TBD',unit if qty else 'TBD',1 if qty else 'TBD',0,prior,'EXCLUDED',ident,'hold_separate',
       'Unmerged. Alternatives and station parts excluded from vehicle totals.', ''])
aa='https://www.asmc.net/m10-x-1-50-x-240-mm-pt-coarse-thread-iso-4762-din-912-class-12-9-socket-head-cap-screw-alloy-steel-black-oxide/'
msp='https://www.mspmetals.com/product/6061-t6-aluminum-round-bar-1-1-2-dia/'
ig='https://www.govolition.com/product/V36-DL-SLW-0552'
pdf='https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf'
fw='https://www.fastener-warehouse.com/Socket-Head-Cap-Screw-Grade-129-p/31312620.htm'
add('01','Transfer gate pair','B gate_L and gate_R',2,'Replaces the prior gate pair. Existing M5 remains provisional.',scope='Alternative')
add('02','A30 tow and strain bridge','B drawbar',1,'Replaces G35 S3 per cassette. Retain clamps. No added battery.',scope='Alternative')
add('03','Station side channels','B cage_L and cage_R',2,'Replaces G36-C. Includes support ledges. X substitutes its own channels.')
add('04','Station register posts','B riser_*',4,'Monolithic 6061 pair per side replaces all S35 D05 tube stock. Reuse D06 only provisionally.')
add('05','Center blade backup','B rest',1,'249 by 44 by 29.9 mm before machining. Independent worktop required.')
add('06','Center post stock','6061-T6 diameter 1.5 in',14.25,'Two 7.125 inch blanks. Certificate and facing additional. Recheck availability.','Stock',msp,qty=14.25,unit='in',cost='1.79')
add('07','Center posts machining','B pillar_350 and pillar_530',2,'176 mm overall each. Stock in G37-06.')
add('08','M10 x 240 class 12.9 PT','ASMC 0000-125914',2,'Two installed per stand. Five minimum. Verify thread runout and grip.','Buy',aa,qty=5,cost='4.7220')
add('09','M10 hardened washer','10.5 x 20 x 2 gauge',2,'Washer hardness and stack unknown.','Buy')
add('10','M10 locked nut','11 mm high gauge',2,'Verify nut class and prevailing engagement.','Buy')
add('11','A30 fork','B fork_tip',1,'Reuses G35 pin and transverse keeper. X uses another fork.')
add('12','Fork screws M6 x 20 class 12.9','Fastener Warehouse 31312620',2,'Station only. Confirm actual full thread and coating.','Buy',fw,cost='.22')
add('13','Index strap','B serpentine',1,'736 by 50 by 12. Prototype slot machining excluded.')
add('14','Guide frame','B portal',1,'Integral ears in B. Excludes attachment to bench.')
add('15','Axial guard shaft','B axial_keep',1,'Cross-bore and certified grade TBD.')
add('16','Keeper retention gauge','B cotter',1,'Envelope only. Requires independent retention.','Review')
add('17','Follower','B follower',1,'8 mm pin with 16 mm shoulder.')
add('18','Lower follower collar','B collar',1,'Thread and independent retention need verification.')
add('19','Parking plunger','B park_up or park_down',1,'One poppet shown at two heights.')
add('20','Parking key','B cross_up or cross_down',1,'Positive safety clip TBD.')
add('21','Parking barrel cap','B barrel_cap',1,'Retention and thrust load unverified.')
add('22','Guide feet M10 x 40','S35 D08 shared stock',2,'Two incremental uses only. S35 eight earlier screws plus two still fit one conditional stock pack.','Buy',
    'https://www.mfsupply.com/Socket_Head_Cap_Screws_p/scm10x40d.htm')
add('23','Spindle axis proposal','igus DL-SLW-0552',1,'Single unit. Four reserve solids include boundary. Support and coupling additional.','Buy',ig)
add('24','Independent metrology bases and stage cradle','External workholding',1,'System engineering and second retention needed. Two reaction plates added to S35 boundaries.','Review',unit='set')
for key,voltage,watts in [('25',48,400),('26',24,260)]:
    add(key,'Wheel motor pair','eWheel S GA-05 i30 '+str(voltage)+' V 140x44',2,
        str(watts)+' W class. Either G37-25 or G37-26. Replaces E-MOTOR and incompatible cord sets. Wheel-side protection remains separate.',
        'Buy',pdf+'#page=7','Alternative','E-MOTOR',system='Mobility')
add('27','Dual-axis comparison','E-2D-F3-05V/05V-RS00/RS00-EA1111/EA1111-SBMO-00/00-OP000',1,
    '111111111-0. Alternative to EE35 controller change. Reconcile logic and braking.','Buy','https://b-drives.com/en/drive-controller/','Alternative','PWR-04',system='Mobility')
add('28','Adapter yokes','7075 left and right',2,'Replaces split fork only. Additional positive restraint required.','Fabricate','adapter.csv','Alternative','ME-06',system='Mobility')
add('29','Wheel screws M6 x 20 class 12.9','Fastener Warehouse 31312620',10,'Five per new wheel. Vendor engagement and grade unresolved. Replaces eight earlier screws.','Buy',fw,'Alternative','ME-05',cost='.22',system='Mobility')
add('30','Interface harness','Power, feedback, brake and thermal leads',2,'One set per side. Retire E-X1 and E-X2 only if wheel selected.','Review',pdf+'#page=12','Alternative',unit='set',system='Mobility')
add('31','Independent output capture and arrest','Shaft failure protection',2,'Dedicated path per side. Zero safety credit for an upstream brake after transmission failure.','Review','arrest.csv','Alternative','E-BASE-STOP',system='Mobility')
for key,label,ref,n,reason in [
 ('32','Carrier enclosure','tray',1,'One per X pack. Stock, lining and manufacture open.'),
 ('33','Carrier lid','lid',1,'One per X pack. No thermal or ingress proof.'),
 ('34','Front fitting','bar',1,'One per X pack. Lead exit and attachment unresolved.'),
 ('35','Lid screws','M4x12 gauges',4,'Thread edge and retaining method unverified.'),
 ('36','Drawbar screws','M4x16 gauges',4,'Four per X pack. Check PCD, prying and engagement.'),
 ('37','Secured connector and pads','X keepout',1,'Unresolved insulation, restraint, charge and discharge interfaces. No supplier approval.'),
 ('38','Extended runners','X runner_L and runner_R',2,'Replaces B runner pair. Same gates move 28 mm.'),
 ('39','Raised guide arches','X arch',2,'Replaces B arch pair.'),
 ('40','Raised liners','X liner',2,'Replaces B liners.'),
 ('41','Extended end catches','X cage',2,'Station change replaces G37-03. Retire forward spacer set, resolve open ports.'),
 ('42','Shorter fork nose','X fork_tip',1,'Station change replaces G37-11.')]:
    add(key,'N20 '+label,ref,n,reason,'Review'if key=='37'else'Buy'if key in ['35','36']else'Fabricate',
        'benchX.csv','Fixture' if int(key)>=41 else 'Alternative')
add('43','N20 replacement port lid','X2 lid',1,'Replaces G37-33. Two lands and service slots, not two new lids.','Fabricate','portsX2.csv','Alternative')
add('44','Split port keeper plates','X2 plate_*',4,'Two halves per exit. Retention-only concept.','Fabricate','portsX2.csv','Alternative')
add('45','Split insulating boot comparison','X2 seal_*',4,'Two halves per exit. Included in G37-37 scope. No pull rating.','Review','portsX2.csv','Alternative')
add('46','Port plate screws','M3 x 10 gauges',8,'Four per exit. Conditional thread depth and grade.','Buy','portsX2.csv','Alternative')
with (p/'increment.csv').open('w',newline='')as h:
    w=csv.writer(h,lineterminator='\n')
    w.writerow(list(bom[0]))
    assert all(len(x)==len(bom[0])for x in hold)
    w.writerows(hold)
assert len(hold)==len({r[0]for r in hold})==46
print(len(hold),'isolated delta comparisons')
