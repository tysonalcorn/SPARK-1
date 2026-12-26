"""S44 illustrated review. No manufacturing dimensions. Run from the supplement directory."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader,simpleSplit
from pathlib import Path
from PIL import Image
import csv,math
def data(f):return list(csv.DictReader(open(f)))
import sys
ref=Path(sys.argv[1])if len(sys.argv)>1 else None
p=canvas.Canvas('S44-illustrated.pdf' if ref else 'S44-review.pdf',pagesize=(792,612),invariant=1,pageCompression=1)
p.setTitle('SPARK-1 | S44 | Exterior and service review')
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
    text(32,32,'SPARK-1    /    S44 + L22     /     INERT CAD',11,N,True)
    text(760,32,tag.upper(),10,T,True,'right')
    text(32,70,title,25,N,True)
    text(32,92,desc,11,M)
    line(32,105,760,105,L)
    line(32,574,760,574,L)
    text(32,594,'DIGITAL REVIEW ONLY     /     NO FABRICATION, LOADING OR POWER',9,O,True)
    text(760,594,'S44    /    %02d   OF   06'%i,9,M,True,'right')
def end(title,body):
    r(32,512,728,51,A);text(44,532,title,11,O,True)
    assert wrap(44,549,body,700,10.5,N,False,12)<=574
    p.showPage()
def tab(x,y,widths,rows,step=21,sz=10):
    for j,row in enumerate(rows):
        r(x,y+j*step,sum(widths),step,N if j==0 else (L if j%2 else B))
        u=x
        for w,s in zip(widths,row):
            font='Helvetica-Bold' if j==0 else 'Helvetica'
            assert p.stringWidth(s,font,sz)<w-7,(s,w)
            text(u+5,y+j*step+step*.68,s,sz,W if j==0 else N,j==0)
            u+=w

def compressed(im):
    import io
    cache=io.BytesIO();im.convert('RGB').save(cache,'JPEG',quality=94,subsampling=0);cache.seek(0)
    return ImageReader(cache)
def fig(name,x,y,w,h):
    img=Image.open('results/'+name+'.png')
    r(x,y,w,h,B)
    p.drawImage(compressed(img),x,612-y-h,width=w,height=h,preserveAspectRatio=True,anchor='c')


def photo(f,x,y,w,h,box=None):
    im=Image.open(f)
    if box:im=im.crop(box)
    p.drawImage(compressed(im),x,612-y-h,width=w,height=h,preserveAspectRatio=True,anchor='c')
def cut(box,x,y,w,h):
    a,b,c,d=box
    photo('results/L22-exterior.png',x,y,w,h,(a,b+158,c,d+158))
page(1,'Design review','The same chassis under both views','Socially Perceptive All-Purpose Robot Kit. One arm, one fixed tray and a 48 in mast-tip envelope.')
photo('results/L22-pair.png',33,118,456,382)
note(510,139,'One digital assembly','1,964 records. A single orthographic camera uses a 1,450 mm vertical field. The installed head is the L22 review geometry.',236)
note(510,249,'What changed','A lower equipment bay sits below the working tray. The forearm gains a two-point cover and the tray gets an inset fascia. All four new shell parts have individual slice records.',236)
note(510,378,'What stays visible','The guarded neck, actual folded arm, hand proxy and cable path remain visible. The amber eye illustrates a planned light state.',236)
end('The two drive tires are CAD models. Four caster cartridges still need actual wheel hardware.','These views omit the caster travel cylinders, access gauges and central exclusion volume. Page 3 locates them separately.')
page(2,'Reference check','What the approved design calls for','The earlier references guide the design language. Only the S44 pair on page 1 has a shared numerical scale.')
if ref:
    photo(ref/'SPARK-1-S04-Concept-Review.png',29,120,234,247)
    photo(ref/'S09-pair.png',282,120,218,247,(5,240,1182,1918))
else:
    photo('results/L22-side.png',32,120,230,247,(0,158,1131,1608))
    cut((128,339,590,991),284,120,215,247)
cut((104,51,1117,1518),527,120,216,247)
note(33,389,'01   S04 design language','Ivory body, navy and orange dome sectors, amber ring and a stepped front. The camera and clear shield remain separate physical parts.',224)
note(282,389,'02   S09 proportions','Keep the long arm and 930 mm shoulder. A rounded shoulder cover, dark forearm inset and orange tray edge pick up the earlier details.',217)
note(528,389,'03   S44 differences','The guarded neck is taller. A service cowl projects below the tray. Cable loop, simplified fingers and open caster positions remain.',223)
end('The earlier gray bumper and black drums had different causes.','The bumper used one gray finish on separate parts. The drums represented caster sweep. They were never solid black wheels.')
page(3,'Appearance and fit','The visible parts and their limits','The finish map is tied to CAD identities. Illustrative lighting is separate from optical qualification.')
cut((355,67,876,482),28,115,230,174);cut((112,601,788,1048),280,115,239,174)
fig('envelopes',532,116,228,172)
note(32,317,'Crown and eye','L22 sectors follow the dome faces. The clear guard and annular diffuser are real solids. The central aperture remains. Light output and optical reflections require measurement.',216)
note(281,317,'Arm and tray','The new cover follows the forearm. Three front screws move 2 mm outward to clear the tray fascia. The hand is still an enclosure proxy. Grip and cable retention are open.',219)
note(533,317,'Clearance overlay','Orange marks the four swivel envelopes, tool zones and lower exclusion volume. The existing pod openings, cladding and central bumper remain in the parked study.',220)
end('The 1 mm cover seam needs a measured registration scheme.','Both halves clear nine straight withdrawal samples each. A 0.65 degree roll strikes the other half in five of six sampled positions.')
page(4,'Equipment bay','A lower bay preserves the tray and eye','Four CAD layers show the proposed arrangement. These views do not authorize insertion, lifting or service.')
for j,(a,bod)in enumerate([
('01    Runners and stays','Two bearing rails share four existing lower axes. Four stays reuse the front post axes. Strength, prying and independent support remain open.'),
('02    Battery section','Upper and near wall hidden. Horizontal 300 x 175 x 150 mm case at Z322.5. This orientation still needs supplier confirmation.'),
('03    Stationary keepers','Two front bars and pads secure the design volume only while installed. Gray-brown connector spaces have no released harness.'),
('04    Split cover','The two printed halves move forward in the exploded view. The metal structure carries the battery. Cover alignment is tolerance-sensitive.')]):
    x=29+(j%2)*370;y=119+(j//2)*191
    fig('bay'+str(j),x,y,162,155)
    note(x+170,y+16,a,bod,179)
end('Removing the frame keepers also frees the pack inside its own sleeve.','The 13.875 kg modeled unit reaches the rail edge after 157.55 mm. A separate moving end restraint and supported receiver must come first.')

page(5,'Fit and fabrication','What can progress on the desktop','Four individual Creator 5 Pro 0.4 mm PETG jobs. Single tool, 8 mm brim, automatic support, no machine files.')
tab(32,127,[127,118,122,129,132,100],[
['Study','Quantity','Total material','Support','Brim','Evidence'],
['Cowl halves','2','309.39 g','5.16 g','2.12 g','Sliced'],
['Tray fascia','1','25.92 g','1.68 g','0.89 g','Sliced'],
['Arm fairing','1','35.89 g','1.83 g','0.92 g','Sliced'],
['Total','4','371.20 g','8.67 g','3.93 g','Offline']],24,10.2)
note(34,279,'Owner preparation','The 0.8 mm cowl relief sits vertically. The broad side lies on the plate. Four jobs predict 10 h 56 min 59 s. The smallest modeled bed-edge margin is 17.482 mm. Inspect first-layer contact, the real toolhead, surface damage, seam and bore fit on a future held coupon.',335)
note(410,279,'Professional work','Runner seats, anti-lift restraints, carrier pocket and metal closures require drawing control and strength evidence. Four cover tools, three tray bits and four forearm bit gauges clear nominally. The relocated tray screws lose 2 mm of original purchase.',334)
note(34,409,'First isolated sample','The detached inspection seat uses four captive bars. The rail meets a stop in all 40 sampled challenges including a missing bar. Loading, hood registration, capture strength and separate shop anchorage are unresolved.',699)
end('No build instructions are released.','The measurements that matter next are rail registration, thread engagement, clear shell withdrawal and independent end restraint.')
page(6,'System limits','The low bay and Hermes occupy the same space','Separate comparison. Retire the old head once. No motor, brake, battery or mobile platform selected.')
tab(32,126,[239,100,122,127,140],[
['Configuration','Total mass','Center height','Payload','Result'],
['L21 / B60, legacy base','64.87 kg','478.59 mm','0.50 kg','Reference'],
['L21 / B60, Hermes','114.94 kg','314.45 mm','0.50 kg','4.94 kg over'],
['L22 / B60, Hermes','112.96 kg','304.62 mm','0.50 kg','2.96 kg over'],
['L22 / N40, Hermes','111.60 kg','304.37 mm','0.50 kg','1.60 kg over']],23,10.2)
note(32,274,'Geometry comes first','All rows include 6.111 kg growth and extended arm. L22 adds a 500 g head allowance. The 365 mm OEM deck cuts 35 new B60 parts. A 127.5 mm rise would clear only the pack. The N40 also sits below this deck.',335)
note(411,274,'The elbow still governs','Under the 22.2 N pull example all 37 elbow poses exceed the 9.6 Nm rated-speed comparison. Peak demand is 11.73 Nm. Twelve 5 N button poses stay under that screen. Grip and braking still need proof.',335)
note(32,408,'Full mission remains the acceptance target','Tray pickup, ordinary unlocked doors with closure and latching, elevator transitions, a multi-floor survey with coverage checks and owner-approved USB-C assistance and export. The alternate N40 clears straight travel but misalignment, independent restraint, low voltage and dispatch reserve remain open.',704)
end('Retain the exterior with a separate low-floor drive architecture.','Require load moments, traction, power-off braking, independent fall restraint and a supported service transfer.')
p.save()
