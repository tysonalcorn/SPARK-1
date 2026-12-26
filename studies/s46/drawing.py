# SPDX-License-Identifier: MIT
"""Assembly dependency drawings for this exact model. Only CAD renders and vectors."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.utils import ImageReader
from pathlib import Path
from PIL import Image
import csv,io,subprocess,math
for f,a in [('DejaVu Sans','R'),('DejaVu Sans:style=Bold','B')]:
 fm.registerFont(TTFont(a,subprocess.check_output(['fc-match','-f','%{file}',f],text=True)))
p=Path('../../work/frames')
w,h=1060,730
pdf=Canvas('illustration/S46-assembly.pdf',pagesize=(w,h),invariant=True)
pdf.setAuthor('SPARK-1 engineering')
pdf.setTitle('S46   |   Assembly sequence and service limits')
navy='#112940'; blue='#385470'; mint='#076968'; orange='#AB4718'; ivory='#F4F4F0';grey='#CED9DE';white='#FFFFFF'
def box(x,y,dx,dy,c):
 pdf.setFillColor(HexColor(c));pdf.rect(x,h-y-dy,dx,dy,fill=1,stroke=0)
def text(x,y,s,z=15,c=navy,b=False,lim=None):
 f='B' if b else 'R'
 assert fm.stringWidth(s,f,z)<(lim or w-16-x),(s,z,x,lim)
 pdf.setFillColor(HexColor(c));pdf.setFont(f,z);pdf.drawString(x,h-y-z,s)
def wrap(x,y,width,s,z=15,c=navy,step=21,b=False):
 a=''
 for t in s.split():
  if fm.stringWidth((a+' '+t).strip(),'B'if b else 'R',z)>width-1:
   text(x,y,a,z,c,b,width);y+=step;a=t
  else:a=(a+' '+t).strip()
 text(x,y,a,z,c,b,width)
 return y+step
def pic(name,x,y,W,H):
 q=Image.open(p/(name+'.png')).convert('RGB');a=min(W/q.width,H/q.height);dx,dy=q.width*a,q.height*a
 if name.startswith('final'):
  q.thumbnail((1190,1310));buf=io.BytesIO();q.save(buf,format='JPEG',quality=91);buf.seek(0);src=ImageReader(buf)
 else:src=ImageReader(q)
 pdf.drawImage(src,x+(W-dx)/2,h-y-(H+dy)/2,width=dx,height=dy)
def title(n,t,k):
 box(0,0,w,98,navy);box(0,94,w,4,'#E07638')
 text(32,14,'SPARK-1   /   S46     •     DIGITAL ASSEMBLY REVIEW',14,'#FFA964',True)
 text(31,39,t,33,white,True);text(790,15,k,14,white,True,240)
 box(32,689,996,1,grey);text(32,698,'HOLD     No fabrication, lifting, service, power or motion.     |     All positions in mm. Drawings are not templates.',13,blue,True)
 text(962,698,'%02d / 07'%n,13,navy,True)
def caption(x,y,t,body,W=448,z=15):
 text(x,y,t,17,mint,True,W)
 return wrap(x,y+28,W,body,z,navy,21)
def hold(s,top=591):
 box(32,top,996,674-top,'#FBF0E8');box(32,top,5,674-top,'#DF7235');text(48,top+14,'HOLD',16,orange,True)
 assert wrap(119,top+12,885,s,15,orange,20)<=676
title(1,'What the parked assembly contains','SCOPE   /   S46-01')
pic('final-skin',28,117,326,456);pic('final-frame',354,117,326,456)
text(46,551,'01     Exterior',15,blue,True);text(367,551,'02     Outer panels removed',15,blue,True)
text(704,129,'1,219.2 mm',33,navy,True);text(704,179,'48 in to the mast tip',17,mint,True)
text(704,215,'Crown hardware     1,141.35',15,blue);text(704,241,'Depth × width     630 × 629.7',15,blue)
y=caption(704,292,'Read in order','The plates follow access dependencies. The separate workshop restraints needed at every stage have no approved design.',306)
y=caption(704,y+15,'What the cutaway means','The same camera shows 1,545 core bodies. The dressed view adds 488 removable parts. Two analysis gauges remain in native CAD only.',307)
hold('The 103.36 kg parked comparison includes 40 kg for drive hardware and its supply, other provisions of 11.08 kg, and a 0.5 kg test object. Missing hardware still needs a measured mass and a mounting design.')
pdf.showPage()
title(2,'The ties go in before the wheels','LOWER FRAME   /   S46-02')
pic('ties',24,109,466,293);pic('outer',534,106,488,296)
a=caption(36,409,'01    Side webs and two cross ties','Orange ties span the webs at X −124 and +108. The four K29 through-stations connect to the upper structure. The teal rollers have 2 mm floor clearance and provide no braking.',459)
b=caption(541,409,'02    Wheel stations, then six pod panels','The wheel centres are X −202 and +176, Y ±236. Two inward plug gauges per unit still need real harnesses. Orange covers are shown 88 mm outboard only to separate parts.',474)
assert max(a,b)<562
text(36,545,'8 × M8 tie positions    /    Z 26 and 54',14,blue,True)
text(541,545,'4 × Ø135 wheel interfaces    /    12 panel retainers',14,blue,True)
hold('Both front tires obstruct the upper forward tie tool. The two inboard roller tools cross the D24 keep-out. All 12 approaches clear only in the bare-stage model before the wheels, pod groups and reservation are occupied. Support, joints and stopping are unqualified.')
pdf.showPage()
title(3,'Keep the two service routes separate','POWER   /   S46-03')
pic('bay',24,109,496,398)
text(52,509,'Front  +X     /     248 mm illustrated displacement',14,blue,True)
text(52,537,'Teal   H20 cart      •      Orange   rear converters',14,mint,True)
y=caption(529,126,'03    Rear equipment first','The AM shelf precedes the upper cart. At the rear, the HC and B5 pair goes in before the four-piece protection bank. Service reverses this order. Both lower rear panels are omitted from the access study.',470)
y=caption(529,y+19,'04    Upper pack only','The 31-body capped cart is a 7.076 kg dimensional study. Both stops must remain engaged until isolation, a separate load-rated restraint and a supported transfer are verified.',470)
y=caption(529,y+19,'Why this order matters','The rear pair meets 15 obstruction boxes with the bank present. With the bank absent it clears 325 mm, including a 1.5 mm side allowance. Unplugging and hand clearance remain open.',470)
assert y<580,y
hold('A level front route clears 500 mm with both restraints and the cowl group omitted. At ±0.35° roll it hits the runner pads. Eight cases clear after a modeled 1.25 mm rise. No lift, external bed or single-failure restraint is qualified. This is not a swap procedure.')
pdf.showPage()
title(4,'Guard access precedes the shoulder','NECK   /   S46-04')
pic('ring',20,108,480,285);pic('strip',537,100,478,289)
a=caption(34,394,'05    Tapered collar and upper quadrant Q2','Teal webs indicate the future shoulder obstruction. The crown remains seated in the model. These drawings omit surrounding trim. The proposed pickups would handle a single panel only.',456)
b=caption(531,394,'06    Two kinds of M4 positions','The outer orange blanks are candidate pickup points. J24_M4_2_2 and _3 attach the upper door. The lower _0 and _1 retain the plinth. Strips and blanks are offset here to identify them.',479)
assert max(a,b)<562
text(34,547,'Ten rear tool positions conflict after the shoulder is present.',14,blue,True)
text(531,547,'No post-assembly service route is credited.',14,blue,True)
hold('A missing pickup permits roll. A free backing strip can miss the screw axis. A small probe reaches the rotor with 0.61 mm guard displacement. Independent support, keyed anti-rotation, controlled approach and protection under load are mandatory before any removal.')
pdf.showPage()
title(5,'The parked lead stays under the tray','ARM SIDE   /   S46-05')
pic('line',28,141,533,359)
text(46,511,'Exploded trim     /     Orange denotes the parked cable.',14,blue,True)
text(46,538,'Rear cheek and return move toward −Y. Apron moves +X.',14,mint,True)
y=caption(562,120,'07    Tray support and stow','The original tray frame, key holder and parked cable stay in place. The two new cheeks share the previous four M4 × 30 locations. The cover carries no tray load.',440)
y=caption(562,y+15,'08    Front and side trim','The teal apron uses three existing M3 stations. The longer side return shields the lower loop. The side sightline now hides about 834 of 873 mm, with 39 mm still visible.',440)
y=caption(562,y+15,'09    Arm and panel review','Curved fingers are shown parked in the master view. Keep a 38 mm engagement target distinct from a verified load. Place the removable wheel panels last in the dependency model.',440)
assert y<580,y
hold('All 36 trim displacement poses clear the final parked CAD, but 26 of 120 separate offset cases failed. Require real bend and retention limits, grip release, arm arrest and deliberate host consent. No physical USB connection, tethered travel or door operation.')
pdf.showPage()
title(6,'Three separate traction layouts','TRADE STUDY   /   S46-06')
text(33,119,'Each view adds one protected pack study. None is fitted in the main robot or counted as a second installed supply.',15,blue,True)
for n,(k,t,a,b,c) in enumerate([
 ('aft','A   Rear transverse','791 × 629.7 mm','8.822 kg    /    24.30 N·m','Keeps the width. Adds 161 mm of depth and conflicts with the original turning envelope.'),
 ('flat','B   Left, flat','630 × 713.7 mm','9.072 kg    /    23.39 N·m','Balances the parked arm. Adds 84 mm of width. At 1% grade the modeled demand rises to 23.70 N·m.'),
 ('edge','C   Left, on edge','630 × 629.7 mm','8.860 kg    /    23.71 N·m','Preserves the footprint. The pack orientation is unverified. Both side options require a new cap relief.')]):
 x=34+336*n
 pic(k,x,157,305,202)
 text(x,374,t,19,navy,True);text(x,408,a,16,mint,True);text(x,435,b,15,blue,True)
 wrap(x,465,306,c,14,navy,19)
text(34,557,'Teal    Proposed bay     /     Orange    Second pack     /     Demand for a 6.35 mm lip under assumed sharing',14,blue,True)
hold('The 23.6 N·m rating is a comparison only. With 43% on one wheel, all three require 24.33 N·m on the same level-floor model. Each also lacks an independently rated receiver and safe power-loss stop. Keep the original exterior while these remain separate.')
pdf.showPage()
title(7,'The 13 revised print studies','PRINT INDEX   /   S46-07')
def column(y,data,head=False):
 for x,s in zip([45,281,388,638,748,853,951],data):text(x,y,s,13,white if head else navy,head)
box(34,122,994,29,navy)
column(128,['Part ID  /  one each','X rotation','Bounds in mm','Layers','Time','PETG g','Edge'],True)
rows=list(csv.DictReader(open('print/plates.csv')))
for i,r in enumerate(rows):
 y=152+24*i
 if i%2==0:box(34,y,994,24,ivory)
 sec=int(r['seconds'])
 column(y+4,[r['id'],r['rotation'].split()[-1]+'°',' × '.join('%.1f'%float(v)for v in r['mm_xyz'].split()),r['layers'],'%d:%02d'%(sec//3600,(sec//60)%60),r['total_g'],'%.1f'%float(r['edge_after_half_mm'])])
text(34,479,'Creator 5 Pro    /    0.4 mm T0    /    PETG 240 → 235 °C    /    85 °C bed    /    8 mm brim',17,mint,True)
wrap(34,515,987,'Offline estimates total 26 h 58 min and 797.62 g including support and brim. Edge is the minimum XY clearance in mm from simulated deposition after a 0.5 mm allowance. Times above are hours and whole minutes.',15,navy,21)
hold('Only the changed parts are indexed. Oriented STLs are review meshes. Verify the actual machine profile, material, screw seats, support extraction, thermal distortion and fit coupons before any further release decision. No machine instructions are included.')
pdf.showPage();pdf.save()

