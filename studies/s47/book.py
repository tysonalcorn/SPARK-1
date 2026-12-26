# SPDX-License-Identifier: MIT
"""Workshop review sheets. Source views from the engineering CAD only."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from io import BytesIO
from PIL import Image
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
from pathlib import Path
p=Path('../../work/frames')
for nm,style in [('A',''),('B','-Bold')]:
 fm.registerFont(TTFont(nm,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+style+'.ttf'))
doc=Canvas('illustration/S47-assembly.pdf',pagesize=(900,630),invariant=1)
doc.setTitle('SPARK-1   /   S47 assembly review')
doc.setAuthor('SPARK-1')
ink='#142D48';blue='#385772';teal='#006D70';rust='#9B3B17';gold='#FFAE6A';ivory='#FBFAF4';light='#E0E9F0'
def rect(x,y,w,h,color):
 doc.setFillColor(HexColor(color));doc.rect(x,630-y-h,w,h,stroke=0,fill=1)
def line(x,y,s,sz=12,f='A',c=ink,lim=None):
 assert fm.stringWidth(s,f,sz)<=(lim or 882-x),(x,y,s)
 doc.setFillColor(HexColor(c));doc.setFont(f,sz);doc.drawString(x,630-y,s)
def body(x,y,s,w,sz=11.5,c=blue):
 for t in simpleSplit(s,'A',sz,w):
  line(x,y,t,sz,'A',c,w+.05);y+=sz*1.4
 return y
def page(n,title,scope):
 rect(0,0,900,630,ivory);rect(0,0,900,95,ink)
 line(30,27,'SPARK-1     /     SOCIAL­LY PERCEPTIVE ALL-PURPOSE ROBOT KIT     /     S47'.replace(chr(173),''),11,'B',gold)
 line(786,27,'0'+str(n)+'  /  06',12,'B',gold)
 line(29,69,title,26,'B','#FFFFFF');line(30,118,scope,12,'B',teal)
 rect(0,592,900,38,ink);line(30,616,'DIGITAL REVIEW     /     No fabrication, handling, charging or motion approval. All dimensions in mm.',11,'B','#FFFFFF')
def image(file,x,y,w,h):
 img=Image.open(p/(file+'.png')).convert('RGB')
 img.thumbnail((int(w*4),int(h*4)))
 data=BytesIO()
 if file.startswith(('alt-','final-')):img.save(data,format='JPEG',quality=95,subsampling=0)
 else:img.save(data,format='PNG')
 data.seek(0)
 doc.drawImage(ImageReader(data),x,630-y-h,w,h,preserveAspectRatio=True,mask='auto')
def block(n,x,file,title,legend,lines):
 rect(x,135,407,204,'#FFFFFF');image(file,x,137,407,200)
 line(x+3,357,legend,10,'B',teal,400)
 line(x+3,389,title,17,'B',ink,400)
 y=415
 for i,s in enumerate(lines):
  line(x+3,y,'%02d'%(n+i),10,'B',rust)
  y=body(x+29,y,s,374,11.2)+7
 assert y<=591,(title,y)
def stop(msg):
 rect(28,549,843,31,'#F7E4D8');line(39,569,msg,10.7,'B',rust,821)
page(1,'The narrow body stays primary','One orthographic camera   /   630 deep   /   1,141.35 to crown   /   1,219.2 to mast')
for x,tag,title in [(30,'alt-skin','629.7 wide'),(308,'alt-frame','Same body, skin off'),(586,'final-skin','714.4 alternative')]:
 image(tag,x,135,270,321);line(x,481,title,16,'B',ink,268)
body(30,509,'The right view adds 84.7 of width. At an 812.8 opening the centered margins fall from 91.55 to 49.20 per side. The upright arm makes the narrow body asymmetric. The right-hand margin on its wheel centerline is only 59.7.',840)
stop('The two body studies use the 90 mm shoulder. The assembly below investigates changes to these parked models.')
doc.showPage()
page(2,'Start with the wheel load path','Primary body   /   detached bench modules   /   common frame support required before any loose component')
block(1,29,'structure','Locate the two cross ties','Orange ties    •    grey cheeks    •    teal roller shaft',[
'The wheel stations are 378 apart along X and 472 apart across Y. Use the two transverse ties as bridge datums. The external support must bypass the wheel contacts.',
'The inherited Ø18 screw head passes through the Ø26.3 cheek bore. Reject that joint. With one front contact missing the loaded projection sits 34.0 outside the three-contact triangle.'])
block(3,463,'capture','Capture the roller on both faces','Orange spreader and cap    •    separated along axle',[
'Low bridge trial only. A Ø44 × 6 steel spreader spans the bore under an M12 × 30. A second cap with four M5 × 25 fasteners catches the shoulder at 0.7 travel.',
'The cap tools enter from the wheel side before either roller goes on. All eight late approaches fail. Both load paths still depend on the same cheek.'])
stop('No roller reaction credited. Require impact, pullout, bearing stack and fastener-loss evidence on a separately held rig.')
doc.showPage()
page(3,'Stage the electrical supports first','Primary body   /   alternative low bridge   /   no connected conductors or active power')
block(5,29,'bridge','Use the space below the deck','Navy controller gauges    •    teal plates    •    orange M5',[
'Four 6 × 108 × 119 plates sit on a 248 × 124 × 5 bridge. Eight M3 × 12 underside screws precede placement on the ties. Stage four M5 × 16 from above before connectors and deck.',
'Twenty-two pairs still intersect the D24 exclusion. Resolve its original purpose before crediting the bay. Cooling, shock isolation and actual controller holes remain open.'])
block(7,463,'guides','Keep the tray accessible','Separated module blocks and shield    •    spacing illustrative',[
'Pre-stage post screws before the pod rail. The tray takes four M4 attachments per side before the modules. All eight late post drivers meet the outer hardware.',
'Vertical refit conflicts on both sides. The left converter and right cable carrier must clear first. The side study in the archive tests a different removal order.'])
stop('No unsupported battery removal. The exploded blocks identify dependencies only. Isolation and capture remain open.')
doc.showPage()
page(4,'Protect the lead and preserve the tray','Primary body   /   asymmetric power leads and the separate front computer-assist cable')
block(9,29,'shoe','Anchor the insulated exit','Split guide    •    orange ferrule and screws    •    teal inserts',[
'In the empty-tray study two M4 × 16 wall screws per side enter from inside. Two M4 × 35 retain the lid. All 16 early tool and screw checks clear. All 16 late checks hit.',
'The proposed jacket ferrule requires factory validation. The offset geometry clears 92 tests. These checks do not establish pull resistance, sealing or insulation.'])
block(11,463,'return','Return the front loop behind trim','Orange lead    •    navy rear cover    •    ivory return',[
'The reshaped return and top ledge share the previous fastener pattern. The illustration separates the pieces for identification. Only the incremental cover motion was sampled.',
'The tray, keyed grip, camera and actual front cable stay visible. Cable bending, release force and host approach remain unresolved. No driving when tethered.'])
stop('Host, display, input and export remain disconnected. No autonomous plugging or use of a real workstation.')
doc.showPage()
page(5,'Load the shoulder and neck separately','Shared studies   /   the external support must retain the arm and head independently of the vehicle')
block(13,29,'joint','Complete the supported root first','90 mm envelope    •    output and case fasteners in navy',[
'The 315 + 305 arm retains its covers. Forty tool paths clear before surrounding hardware. Thirty-eight fail afterward. The supplier length and connector exit need confirmation.',
'The 500 g level case needs 32.92 N·m against 50 at rated speed but 25 at 30 rpm. A one-degree arrest after a five-degree fall is a separate load case.'])
block(15,463,'collar','Keep the crown independently held','Four inspection panels    •    orange M4 screws    •    backers',[
'The four inspection leaves and eight backers replace the old cover stack. The L25 moving cartridge is excluded. Separate unloaded pickup tooling is required at each quadrant.',
'Six larger-offset approaches bind. All eight conservative transition gauges contact their sleeves. A clear screw axis alone cannot establish release.'])
stop('Head service and handling held. The installed yaw comparison and alternate static brake cannot certify dynamic arrest.')
doc.showPage()
page(6,'Compare the two wider retention studies','Unapproved 714.4 body only   /   two separated stops at X ±47   /   tray offset for identification')
block(17,29,'stop','Two 48 V envelopes','Navy wings    •    amber stops    •    teal carrier floor',[
'The standard guide bores are at 309. Each added steel stop uses two Ø8 pilots and two M4 × 14 screws from below. The covers must clear before tool entry.',
'The separate 52 V floor and pad share material with these stops. Cutting only the pad and floor still obstructs the lift at 1.1. Reject that substitution.'])
block(19,463,'reindexed','Separate 52 V traction trial','Revised notches    •    stop centerline at 337.5',[
'Moving both traction stops out by 6 needs new wing and bed ends, two floor notches and matching panel slots. A relocated receiver is a separate fixture change.',
'An original receiver strikes the new wings. A shifted receiver clears sampled checks only. Independent support, key strength, connector clearance and tilt remain open.'])
stop('Use the study-specific print index. Never stack alternative packs, fixtures or prices into one bill of materials.')
doc.showPage()
doc.save()

