"""S41 illustrated review. No manufacturing dimensions. Run from the supplement directory."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader,simpleSplit
from pathlib import Path
from PIL import Image
import csv,math
def data(f):return list(csv.DictReader(open(f)))
p=canvas.Canvas('S41-review.pdf',pagesize=(792,612),invariant=1,pageCompression=1)
p.setTitle('SPARK-1 | S41 | Stationary torso • support review')
p.setAuthor('SPARK-1')
N='#122F48';O='#A83B12';M='#405F75';T='#006D70';W='#FFFFFF';L='#E4ECEF';A='#FFF1E4';B='#F7F8F4'
def r(x,y,w,h,color):
    p.setFillColor(HexColor(color));p.rect(x,612-y-h,w,h,stroke=0,fill=1)
def line(x,y,u,v,color=M,sz=1):
    p.setStrokeColor(HexColor(color));p.setLineWidth(sz);p.line(x,612-y,u,612-v)
def circle(x,y,radius,c=N):
    p.setFillColor(HexColor(c));p.circle(x,612-y,radius,fill=1,stroke=0)
def text(x,y,s,sz=11,c=N,b=False,align='left'):
    p.setFillColor(HexColor(c))
    p.setFont('Helvetica-Bold' if b else 'Helvetica',sz)
    getattr(p,{'left':'drawString','right':'drawRightString','mid':'drawCentredString'}[align])(x,612-y,s)
def wrap(x,y,s,w=330,sz=11,c=M,b=False,ld=14):
    for row in simpleSplit(s,'Helvetica-Bold' if b else 'Helvetica',sz,w):
        text(x,y,row,sz,c,b);y+=ld
    return y
def sub(x,y,s):text(x,y,s,13,N,True)
def note(x,y,title,body,w=335):
    sub(x,y,title)
    return wrap(x,y+18,body,w,10.8)
def page(i,tag,title,desc):
    r(0,0,792,612,W);r(0,0,792,7,O)
    text(32,32,'SPARK-1    /    S41     +     INERT CAD',11,N,True)
    text(760,32,tag.upper(),10,T,True,'right')
    text(32,70,title,25,N,True)
    text(32,92,desc,11,M)
    line(32,105,760,105,L)
    line(32,574,760,574,L)
    text(32,594,'DIGITAL REVIEW ONLY     /     NO FABRICATION, LOADING OR POWER',9,O,True)
    text(760,594,'S41    /    %02d   OF   05'%i,9,M,True,'right')
def end(title,body):
    r(32,512,728,51,A);text(44,532,title,11,O,True)
    assert wrap(44,549,body,700,10.5,N,False,12)<=574
    p.showPage()
def tile(file,num,x,y,w,h,crop=0):
    im=Image.open('../s39/results/'+file+'.png')
    u=54+997*(num%2);v=230+647*(num//2)
    im=im.crop((u+crop,v,u+940-crop,v+437))
    r(x,y,w,h,B)
    p.drawImage(ImageReader(im),x,612-y-h,width=w,height=h,preserveAspectRatio=True,anchor='c')
def tab(x,y,widths,rows,step=21,sz=10):
    for j,row in enumerate(rows):
        r(x,y+j*step,sum(widths),step,N if j==0 else (L if j%2 else B))
        u=x
        for w,s in zip(widths,row):
            font='Helvetica-Bold' if j==0 else 'Helvetica'
            assert p.stringWidth(s,font,sz)<w-7,(s,w)
            text(u+5,y+j*step+step*.68,s,sz,W if j==0 else N,j==0)
            u+=w

def fig(name,x,y,w,h):
    img=Image.open('results/'+name+'.png')
    r(x,y,w,h,B)
    p.drawImage(ImageReader(img),x,612-y-h,width=w,height=h,preserveAspectRatio=True,anchor='c')
page(1,'Scope   /   geometry only','What the torso study includes','Socially Perceptive All-Purpose Robot Kit     /     Rear-left CAD views at one scale     /     Dimensions in mm')
for i,cap in enumerate(['01   Frame and table patch','02   Seats and dummy','03   Eight shell quarters']):
    x=32+245*i
    fig(['frame','seats','skin'][i],x,117,238,267)
    text(x,402,cap,12,N,True)
    line(x+15,368,x+15+100*267*1.23/1120,368,O,2)
    text(x+15,358,'100 mm',8,N,True)
note(32,430,'U    Upright model held','348 solid records. The anchored-table drawing ends at a local patch. No floor, support frame, loose-part restraint or rated anchorage is implied.',347)
note(402,430,'B    Separate horizontal review','Page 3 isolates two posts and three crossrails. This keeps the same joint and tool questions in view while removing the high center of gravity.',351)
end('Neither view authorizes a physical build.','The approved 48-inch exterior stays unchanged. Only the central section from plate Z175.3 to rail top Z865 is shown. There is no head, battery, arm, payload or moving base in either study.')
page(2,'Joint   /   shared by both studies','One joint determines whether the kit can start','14060 envelope    /    75-3581 reference set on each leg    /    The stamped corners and locking faces still need evidence')
fig('angle1',32,119,351,181);fig('angle0',401,119,351,181)
note(32,320,'01   Exploded corner, two sets','The angle has 18 mm legs, a 3 mm wall and 2 mm tab projections. Each M5 x 8 has a cylindrical head envelope and one square 14122 nut. No thread strength is modeled.',343)
note(402,320,'02   Nominal seat','A screw center 10.65 from the opposite seating face leaves 0.36 between the nominal head sweep and the other head. The wider comparator leaves only 0.15.',347)
note(32,411,'03   Two ways the parts can bind','A center at 11.00 fouls the assumed tab taper. At 10.65 the inferred diagonal rail web can still clip a square nut. Verify both directions with the same delivered hardware.',348)
note(402,411,'04   Driver order','The 33 mm slim driver clears 56 stations in the open frame. A 95 mm extension fails at 12. This screen excludes ratchet swing, finger room and access to an actual seated hex.',348)
end('Require the actual mating section first.','A square edge needs at least 0.061 mm of ideal relief under one inferred rail section. This is a sensitivity result. It is not a machining allowance. Do not modify supplier hardware.')
page(3,'B    /    horizontal only','Review the rear ladder flat and in isolation','The 657 mm rails run horizontally here. Teal marks two primary lines. Orange bars are independent catch positions.')
fig('supports',32,119,350,176);fig('captive',402,119,350,176)
text(33,310,'01   Separate foundations required',12,N,True);text(403,310,'02   Capped position in CAD',12,N,True)
fig('detail',32,325,286,168)
note(337,339,'03   Tools precede the cap hardware','All 12 early bit paths clear on a separately supported ladder. Four hit the bed hardware later. Reserve slide nuts before closing ends. Do not rely on uncapped bars during transfer.',412)
note(337,422,'04   Loss of one support','The rigid assembly begins contacting the backup near 2 mm of fall. With 0.1 mm assumed stopping travel a linear spring model peaks near 411 N. Real deflection and impact are unknown.',415)
end('Keep B flat. No upright transition is designed.','The 35-piece ladder is about 1 kg. Its 94 fixture pieces still lack a rated substrate and separately landed backup. Loose parts, installation, reversal, rotation and loss of a foundation need independent containment.')
page(4,'U    /    anchor and access','The table interface controls assembly order','Four M10 proxies at X and Y ±130    /    Four M5 post screws at X ±62, Y ±125    /    No tightening values assigned')
fig('foot',32,118,354,186)
note(402,134,'01   Anchor before closing panels','The table bolt bears on a 20 mm washer. Its nut also needs support underneath. A 28 mm tool ending at Z350 clears four stations. A longer approach to Z450 hits the front skin twice.',347)
note(402,226,'02   The underside is blocked','The foot screw cannot pass through the solid table. Four Ø12 access holes clear the tool model in a separate plate. Its local bearing, restraint and strength need assessment.',347)
note(32,335,'03   Keep a separate load path','A missing support and 100 N side challenge with a 2 kg gauge demand up to 378 N at one table stud or 597 N at one post. Loss of a whole row cannot be held by two vertical forces alone.',343)
note(402,335,'04   The head stays separate','G41 clears the empty upright in the seated comparison. The L19 support overlaps G41 in 54 solid pairs. Do not combine them. A separate head bench avoids this shared space.',348)
text(32,463,'Fitting order for digital review',11,T,True)
wrap(32,482,'Spare slot nuts, inside lugs, rear rib, supported controller holder, tabs, then panels. See README for the separate restraint gates.',716,10.8)
end('Do not stand, load or lift this assembly.','The exposed upright can overturn under a small push. No anchor capacity follows from a bolt proof load. Substrate, plate, post threads, alternate catch and lifting method are all open.')
page(5,'Inventory    /    future workshop review','What can be reviewed at home','Read inventory.csv by scope. B reuses selected U parts. The fabrication and power gates remain closed.')
tab(32,120,[174,174,136,244],[['Scope','Gauge records','Partial USD','Exclusions'],['B   Rear ladder','35 plus 94 fixture','49.17','Fixture, supports, labor and tests'],['U   Upright','331 plus 17 table','576.33','Anchors, tooling, machining and catch'],['PETG   One color','5 coupons, 8 quarters','43.98','Rejects, colors, setup and labor']],22)
note(32,236,'Home bench after a separate approval','Inspect received dimensions, label cut stock and verify nut order. Compare detached hole, pitch and clip coupons. A slim driver, caliper, square and actual captive-screw travel gauge would be needed.',347)
note(402,236,'Qualified shop or fixture designer','Match drill and spot-face the base, verify posts and taps, cut and gauge repeated blocks, qualify locking interfaces and design the anchored supports and catch for handling and loss cases.',347)
note(32,343,'Flashforge Creator 5 Pro','Eight upright quarters and five coupons total 965.88 g and 32 h 36 min in the offline replay. Minimum bed edge is 36.15 mm after allowance. Highest deposited Z is 208.45 mm.',344)
note(402,343,'Check the resolved material profile','The same geometry and time resulted from two temperature pairs. See profile-urls.csv for corrected source ancestry. Check native settings, parked tools, purge, PEI, supports, brim and tall-part adhesion.',350)
text(32,477,'All values are model or archived catalog comparisons. Keep alternative material and labor scenarios separate.',11,T,True)
end('Disposition    /    CAD and detached inspection planning only','No source releases the fixture, printer operation, anchors, head mount or vehicle. This package preserves the public register and does not specify a purchase list.')
p.save()

