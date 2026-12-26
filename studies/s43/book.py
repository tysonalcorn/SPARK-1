"""S43 illustrated review. No manufacturing dimensions. Run from the supplement directory."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader,simpleSplit
from pathlib import Path
from PIL import Image
import csv,math
def data(f):return list(csv.DictReader(open(f)))
p=canvas.Canvas('S43-review.pdf',pagesize=(792,612),invariant=1,pageCompression=1)
p.setTitle('SPARK-1 | S43 | Owner workshop • interface review')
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
    text(32,32,'SPARK-1    /    S43     +     INERT CAD',11,N,True)
    text(760,32,tag.upper(),10,T,True,'right')
    text(32,70,title,25,N,True)
    text(32,92,desc,11,M)
    line(32,105,760,105,L)
    line(32,574,760,574,L)
    text(32,594,'DIGITAL REVIEW ONLY     /     NO FABRICATION, LOADING OR POWER',9,O,True)
    text(760,594,'S43    /    %02d   OF   06'%i,9,M,True,'right')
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

page(1,'Integration    /    geometry','What the parked model actually contains','SPARK-1   /   Socially Perceptive All-Purpose Robot Kit      •      Same camera and scale in both views')
fig('exterior',32,116,272,383);fig('open',308,116,272,383)
text(42,139,'01   /   SKIN',9,N,True);text(318,139,'02   /   OPEN',9,N,True)
note(597,136,'48.0 in overall','1,219.2 mm to the mast. The eye, tray, arm posture and original skins keep the approved silhouette.',159)
note(597,244,'1,977 bodies','S30 parked lower assembly, L20 neck and four new aluminum members. Black drums show caster travel only.',159)
note(597,366,'Review limits','No OEM base or large pack is installed. All guards, supports, wire runs and braking need verification.',159)
end('Study decision','Keep the full model for fit review. Advance only two separate, captured samples to a joint and containment review. No physical step is cleared.')
page(2,'Bench    /    detached articles','One plate, two separate checks','Each 230 mm sacrificial rail lies flat. The top guard is hidden in these CAD views. The base still needs independent anchorage.')
fig('plate',32,119,304,225);fig('joint',345,119,237,225)
note(596,136,'A   /   Corner','Three through-keepers per member. Teal shows the matched bracket. Orange shows the two screw heads. The far screw obstructs the first tool when installed too early.',159)
text(596,298,'27 BODIES',10,T,True)
fig('panel',32,351,336,152)
note(385,375,'B   /   Captive panel','The 126 mm skin strip retains its 96 mm pattern. The four slot nuts need preloading into the rail. The center keeper socket is blocked after the skin seats. Never combine this 80/20 sample with the MISUMI corner.',356)
end('The first risk occurs before the last fastener is installed','The beams can move before closure. A shop must define independent supports and loose hardware containment for loading, adjustment and removal. A clear cover volume gives no impact rating.')
page(3,'Sequence    /    evidence','Tool order changes the result','Arrows describe dependency between virtual checks. They do not authorize assembly, lifting or load testing.')
tab(32,120,[180,308,240],[
['Bench review','CAD evidence','Remaining evidence'],
['01    Plate and hold-downs','Three M8 paths per rail. Guard off.','Bed anchor, side walls and closure'],
['02    Panel nut loading','12 blocked crossings after pins enter','Control loose nuts before full capture'],
['03    Early sockets','9 top and 9 underside paths clear','Keeper lock and shoulder height'],
['04    A before B','Both 4.65 and 10 mm driver gauges clear','Head seating, real tabs and threads'],
['05    Cover afterwards','Two panel driver approaches clear','Retainer rating and one-loss proof'],
['06    Closed check','60 of 60 displaced rail cases meet metal','Dynamic test and plate restraint']
],25,10)
note(32,330,'Matched corner','Nominal 10 mm screw minus 4.5 mm leg, 2 mm lip and 3.3 mm nut depth gives only 0.20 mm projection. A dimensional challenge reaches minus 0.30 mm. Full thread overlap and torque are open.',341)
note(406,330,'Containment','The nominal radial gap at each shank is 0.70 mm and axial freedom is 0.75 mm. At 1 degree of roll the samples can still move. At 2 degrees they touch in the model. No free-fall or impact capacity follows.',335)
note(32,440,'Practical split','Supplier-cut pieces, shop-made gauges and independently approved restraint come first. Owner tasks remain file comparison and visual review until those gates close.',698)
end('Keep supplier systems separate','A published corner load applies only to its test arrangement. The old lip conflict cannot be cleared by borrowing a different brand of screw or by assuming the extrusion carries a drilled load.')
page(4,'Interface    /    neck','Four bars tie the two support patterns together','The two long teal rails locate the collar. The two shorter members support the motor foot at the current post spacing.')
fig('mount',32,117,407,285)
note(455,132,'01   /   Bench module','Four stay screws and eight wing screws approach from below before placement. The six post screws need access from above before the crown.',287)
note(455,235,'02   /   Drive seat','The eight lower M5 screws enter from above. The lower bars are tapped receivers. The drive housing and bearing obstruct late service.',287)
note(455,338,'03   /   Guard and pins','Eight radial screws interfere on vertical transfer. The separate, pins-out service comparison clears the sampled radial positions. Pin recovery and tool access need proof.',287)
text(40,427,'ASSEMBLY CHECK     /     EARLY AND LATE ACCESS',10,T,True)
wrap(40,447,'The new rail arrangement clears 62 exact contact checks. A 0.10 mm locator shift clashes in both crossmembers. There is no specified positive axial pin retention.',382,10.5)
end('The upper stage is still a fit comparison','The 9.93 kg budget includes the motor, guards, replacement rails and six post screws. Independent support, anti-drop hardware, jaw and restraint proof and protected service remain open.')
page(5,'Mission    /    mass and energy','What remains after the major components','The 110 kg comparison is a study point. The MP-400 catalog payload applies to a top plate under specified conditions.')
tab(32,125,[121,118,115,121,130,123],[
['Payload pack','Pack mass','Unallocated*','With arm**','High use','Overlap case'],
['N40   1,920 Wh','11.1 kg','9.53 kg','5.94 kg','-239 Wh','-558 Wh'],
['N50   2,400 Wh','13.8 kg','6.83 kg','3.24 kg','+49 Wh','-270 Wh'],
['N60   2,880 Wh','16.6 kg','4.03 kg','0.44 kg','+337 Wh','+18 Wh']
],28,10.2)
wrap(32,257,'*   Includes 70 kg base, receiver, short posts, temporary frame allowance, revised upper and three bare actuators. No allowance for the rest of the arm, equipment, restraint, tray, harness or rework in that figure.',716,10)
wrap(32,294,'**  Replaces 2.35 kg of bare actuators with a 5.938 kg arm sensitivity. Extra positive arrest and all other omissions still count. The old and new mount systems are alternatives.',716,10)
note(32,357,'Space closes first','The centered N60 above the G42 adapter intersects 75 retained bodies. The MP-400 bounding envelope alone reaches 349. Smaller drives still need approved mounts and independent braking.',331)
note(408,357,'Traction is a separate energy source','469.38 minutes on the mission clock require about 13.04 nominal hours at 60 percent dispatch. The advertised 10 hours give no loaded duration guarantee. All powered use remains closed.',331)
end('Preserve the mission','Three floors and 24 authorized rooms still require reliable doors, elevators, safe retreat, private capture and user-approved export. A second power source does not establish full mobility or coverage.')
page(6,'Alternative    /    no selection','The base must carry the overturning moment','48 V Hermes comparison   /   60 kg base, 50 kg rated payload. The 300 mm center-height screen is a project sensitivity only.')
tab(32,125,[400,133,195],[
['N60 low bay   /   10 kg open allocation','Gross mass','Maximum bare-base CG height'],
['R46 neck, empty hand','106.565 kg','64.51 mm'],
['S43 supported geometry, empty hand','107.988 kg','50.43 mm'],
['S43 with 500 g at shoulder','108.488 kg','45.18 mm'],
['S43 with 500 g and hypothetical 3.5 kg cut at Z940','104.988 kg','82.52 mm']
],27,10)
note(33,289,'Why upper mass matters','If the base center is 100 mm high, S43 with the carried object would need 5.14 kg removed near Z940. Replacing a bearing alone cannot provide that change. The actual bare center and permissible moments are unknown.',342)
note(408,289,'Why the pack still fails','N60 leaves 29 mm above the nominal base for everything below the pack. With 3 mm clearance the case overlaps 129 retained records, including 42 tray components. A lower shelf and a clear route both need new evidence.',338)
note(33,410,'Preserve the powered mission','A lower-loss supply assumption leaves 93.81 Wh on one N60. Two N40 starts leave 48.58 Wh on the worst leg and require supervised exchange. Both need separately verified drive endurance and braking.',704)
end('Decision before further metalwork','Obtain actual receiver geometry, loaded center and allowable moments for the exact variant. Keep the approved exterior and stationary tabletop work separate while the full-system packaging remains unresolved.')
p.save()

