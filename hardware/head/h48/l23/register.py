"""Safety, build and order register delta only. Does not edit the vehicle BOM."""
from neck import *
def tab(s):return list(csv.DictReader(open(s+'.csv')))
rows=[];mass=tab('mass')
def entry(what,scope,qt,unit,order,price,link,why,keys=(),inc=True):
    keys=list(keys);g=sum(float(r['grams'])for r in mass if r['id']in keys)
    rows.append(dict(item=what,scope=scope,installed_qty=qt,unit=unit,order=order,reference_price_USD=price,order_extension_USD=price if price!='TBD'else 'TBD',as_of_UTC='2026-12-26',source=link,model_g=round(g,4)if keys and inc else 'see note',ids='|'.join(keys),disposition=why,release=0))
old=[r['id']for r in tab('L22-mass')if retired(r['id'])]
entry('Retire guard subparts and four old stays','delete',68,'occurrence','none','TBD','L22-mass.csv','Remove 547.930921 g before adding L23. No refund assumed.',old,False)
entry('Split guard sectors 0,1,2,3','print candidate',4,'part','existing PETG or pooled spool','TBD','plates.csv','261.33 g includes support and brim. Reserve 313.60 g with 20 percent overage. No additive PETG order if covered.',[f'J23_shell{i}'for i in range(4)])
entry('Turned and milled support posts','machining',4,'part','one shared bar lot','TBD','kit.step','6061 stock proposal diameter 19.05 mm, length 203 mm includes four cuts. Assumes lathe, indexed flats and taps. Check chuck allowance and tolerance before quote.',[f'J23_boss{i}'for i in range(4)])
entry('goBILDA 2800-0004-0014, M4x14','buy comparison',8,'screw','1 pack of 25',3.69,'https://www.gobilda.com/m4-x-0-7mm-zinc-plated-socket-head-screw-14mm-length/','2.1 g each per catalog. 16.8 g fitted, 17 spare, 52.5 g stock. CAD steel volumes conservative. Socket, grade and retention pending. Do not add if available pooled.',[f'J23_{h}{i}'for h in ['low','high']for i in range(4)])
entry('Existing M5x20 bottom fasteners','carry',4,'screw','reuse positions','TBD','fasteners.csv','Already counted. Confirm grade, engagement and new post finish.',[r['id']for r in mass if r['id'].startswith('stay_M5')])
entry('Crown and collar surface masks','finish',1,'mask kit','shared finish','TBD','masks.csv','No added structural parts. Charge real coating mass once.')
entry('S45 retrieval fairing and perch swap','systems owned',1,'carrier','systems register','TBD','interface45/centroids.csv','Signed +233.301377 g already charged within S45 gravity. No head purchasing.')
entry('Inert tabletop base','alternative','1','breadboard','off vehicle','TBD','https://www.edmundoptics.com/p/300mm-x-300mm-breadboard/11309','Reference 54-638 plus unknown anchored foundation and restraint, separate from vehicle.')
entry('Independent retention and restraint','hold','TBD','assembly','unspecified','TBD','SERVICE.md','Required, handle and anchor proofs absent. No procurement grade part.')
entry('ME2131-S09 power and Ethernet rotary connection','hold',1,'assembly','quote required','TBD','https://www.moflon.com/pdf/me2131.pdf','Upper provision only, dimensions and ratings open. Do not order both this and any earlier ring.')
entry('Type 8981.29001 size 90 or 100','rejected comparison','none','assembly','none','TBD','https://mayr.com.sg/wp-content/uploads/2025/03/p_898000_v06_en_05_10_2023.pdf','Separate rejected trials. No charge to nominal assembly.')
save('delta',rows)
print('order groups',len(rows))
