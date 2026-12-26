"""S42 illustrated review. No manufacturing dimensions. Run from the supplement directory."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader,simpleSplit
from pathlib import Path
from PIL import Image
import csv,math
def data(f):return list(csv.DictReader(open(f)))
p=canvas.Canvas('S42-review.pdf',pagesize=(792,612),invariant=1,pageCompression=1)
p.setTitle('SPARK-1 | S42 | Owner workshop • interface review')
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
    text(32,32,'SPARK-1    /    S42     +     INERT CAD',11,N,True)
    text(760,32,tag.upper(),10,T,True,'right')
    text(32,70,title,25,N,True)
    text(32,92,desc,11,M)
    line(32,105,760,105,L)
    line(32,574,760,574,L)
    text(32,594,'DIGITAL REVIEW ONLY     /     NO FABRICATION, LOADING OR POWER',9,O,True)
    text(760,594,'S42    /    %02d   OF   04'%i,9,M,True,'right')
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

page(1,'Decision    /    support strategy','Start with two small interfaces','Keep the 48-inch SPARK-1 design. Resolve the fastener fits before asking an owner to handle a full frame.')
fig('joint',32,122,221,191)
fig('seat',265,122,236,191)
fig('whole',513,122,247,191)
for x,title,body in [
 (32,'01   One square corner','Two 230 mm rails, one angle and two bolt sets. Each rail rests separately on a flat support.'),
 (265,'02   One skin seam','The drilled rail from 01 returns here with two backing tabs and a 96 mm pitch panel sample.'),
 (513,'03   Supplier-built frame','Conditional next step. Inspect one face at a time on a qualified bench. No overhead loads.')]:
    note(x,336,title,body,215)
r(32,411,728,78,L)
text(45,432,'The next evidence to request',12,N,True)
wrap(45,450,'Obtain the supplier corner stack, allowed preload and assembly sequence. Independently qualify the support for each loose part, including loss of one restraint. Only then review a detached fit test. All three views show digital geometry with approximate tool envelopes in orange.',690,11)
end('Decision   /   Hold the full stand','The earlier setup allows an 80 mm loose-rib fall. The separate upright study exceeds surviving M6 proof by 1.72 kN in one case. The flat studies exclude the head, battery and arm. No purchase or workshop action is authorized.')
page(2,'Detached samples    /    inspection gates','Small differences decide the fit','Orthogonal faces and empty tool paths are necessary checks. The real nut edge, tab taper and clip travel still matter.')
fig('cornerDetail',32,119,330,182)
fig('seat',32,312,330,185)
note(385,142,'01   Corner  /  14060 and two 75-3581 sets','The 10.65 mm axis leaves 0.186 mm at the tab when square. The modeled nut touches the tab at 6.15 degrees of yaw, before it reaches the slot wall at 6.78 degrees. Actual hardware can differ.',362)
note(385,235,'Evidence needed','Verify the full lip, lead-in, thread protrusion, usable driver angle, anti-rotation geometry and torque limit. A clean visual fit at zero yaw does not settle the joint.',362)
note(385,338,'02   Skin  /  section_96','Two holes at 67 and 163 mm share the same marked end. Transferring from the opposite end can spend 0.62 mm on 0.30 mm radial clearance in the assumed tolerance stack.',357)
note(385,422,'Evidence needed','Measure the drill datum, retainer groove, captive stroke and pull resistance. A 4.25 mm draw leaves 0.10 mm at the closest modeled clip. Require a real positive stop.',357)
end('Both samples require independent containment','Clamp bodies represent clearance and reach only. The support, secondary restraint and loose hardware catch still need a load rating, a physical inspection plan and a separate approval. No clamp force or friction carries safety credit.')
page(3,'Frame    /    alternative face presentations','Ask the shop to deliver a captive core','The same 240 frame parts appear in each view. Only four curved panels and their 16 fastener pieces occupy the upper face.')
for k,y,title,body in [
 ('assembled',117,'A   Bare core','The two forward lugs must precede the rear middle rail. Require captive transport hardware on the unused slots. Four lower clamps and six stops share the same table.'),
 ('front',248,'B   Front face up','Keep the opposite side empty. The clamp envelopes must swing in above their pads. Dropping them vertically strikes the frame. Only the slim driver clears all eight positions here.'),
 ('back',379,'C   Rear face up','All panels come off before any supported turnover. The rear clamp overlaps the electrical blank, so leave that entire module out. A qualified transfer and independent restraint remain open.')]:
    fig(k,32,y,305,125)
    note(356,y+23,title,body,373)
end('No freestanding trial or manual flip','The poses are separate fixture states. Clamp installation, loss of support, secure transfer and local bearing need review. This package supplies no lifting or hand-support procedure.')
page(4,'Decision record    /    cost and next work','Use a shared bench before buying a stand','USD reference subsets only. Unknown machining, fixtures, freight and qualification remain open. The rows are separate decisions.')
tab(32,120,[171,100,457],[['Scope','Reference','What the figure covers'],['Two sample studies','$22.62','Rail, cuts, holes, angle, bolt sets and four extra nuts. Excludes custom seats.'],['Reusable small clamps','$21.94','Four clearance references. No independent restraint included.'],['Pre-cut core','$308.72','Stock, standard cuts and holes, tap comparison, brackets and nuts. Labor open.'],['Shared shop comparison','$904.60','New table, four clamp references and six stops. No rating for this assembly.'],['Print scenario','$43.98','Two one-color PETG spools for the inherited 13-plate estimate. No print release.']],23,10)
fig('jaw',32,277,259,211)
note(310,298,'Bench check   /   96 mm grid','The 120 kg table rating does not cover a lost clamp, pull-out, edge loading or transfer. A 6 mm shift plus 0.5 degree rotation can bring the lower post over a hole. Confirm top and underside access.',430)
note(310,389,'Route to the complete robot','Qualify structural joints and independent support first. Then recheck the powered base, restrained head and arm, usable tray, battery access and survey sensors together. The multi-floor mission and authorized USB-C assistance remain separate acceptance tests.',430)
end('Review record   /   see README, scope.csv, mapping.csv and gates.csv','643 solid records include repeated poses and tooling. They are not 643 parts to order. No selected drive, energy source, elevated support, powered operation or vehicle build is released.')
p.save()
