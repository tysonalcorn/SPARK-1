"""Three original illustrated engineering review sheets. Regenerate from visual.py outputs."""
from pathlib import Path
import sys,csv
import reportlab.rl_config
reportlab.rl_config.useA85=0
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader,simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
root=Path(__file__).resolve().parent
pics=Path(sys.argv[1])
W,H=940,664
can=Canvas(str(root/'SPARK-1-L11-Review.pdf'),pagesize=(W,H),invariant=1,pageCompression=1)
can.setTitle('SPARK-1   /   L11     Fixed sensors and parked service')
can.setAuthor('SPARK-1 Engineering')
can.setSubject('Original CAD sections and digital screening results')
navy='#112B48'
teal='#007872'
ink='#405368'
orange='#B53D0A'
pale='#F1F5F6'
white='#FFFFFF'
def box(x,y,w,h,color):
    can.setFillColor(HexColor(color))
    can.rect(x,H-y-h,w,h,stroke=0,fill=1)
def tx(x,y,t,n=12,c=navy,b=False,w=None):
    font='Helvetica-Bold'if b else 'Helvetica'
    assert w is None or stringWidth(t,font,n)<w,(t,w)
    can.setFillColor(HexColor(c))
    can.setFont(font,n)
    can.drawString(x,H-y,t)
def note(x,y,w,t,n=12,maxlines=4,c=ink):
    lines=simpleSplit(t,'Helvetica',n,w)
    assert len(lines)<=maxlines,(len(lines),t)
    for i,line in enumerate(lines):tx(x,y+i*n*1.31,line,n,c)
def pic(k,x,y,w,h):
    a=ImageReader(str(pics/(k+'.png')))
    u,v=a.getSize()
    r=min(w/u,h/v)
    box(x,y,w,h,pale)
    can.drawImage(a,x+(w-r*u)/2,H-y-(h+r*v)/2,r*u,r*v)
def begin(i,section,title):
    box(0,0,W,H,white)
    box(0,0,W,6,teal)
    tx(32,31,'SPARK-1    /    L11     +     G35',11,navy,True)
    tx(253,31,section.upper(),11,teal,True)
    tx(805,31,'CAD     /     0%d    of    03'%i,10,ink,True)
    tx(31,72,title,29,navy,True,884)
    box(32,626,876,1,'#CBD6DA')
    tx(32,646,'DIGITAL REVIEW ONLY     /     No fabrication, lifting, power, travel or recording approval',10,orange,True)
    tx(758,646,'2026-12-25     /     mm, USD',10,ink)
def title(x,y,t,w=550):tx(x,y,t,15,navy,True,w)
def band(x,y,w,label,value):
    box(x,y,w,52,navy)
    tx(x+14,y+21,label,10,'#B4E5DE',True)
    tx(x+14,y+42,value,14,white,True,w-22)

begin(1,'Sightlines','Fixed sensors keep their view as the eye turns')
pic('full',32,94,328,464)
band(32,558,328,'PARKED HEIGHT   /   FLOOR TO ANTENNA TIP','1,219.2 mm   /   48.0 in')
for i,(k,h,t) in enumerate([
 ('front','Three front sensors','The central shelf keeps the forward C1 above three short-range boards. They look ahead from X194, Z478. The rear C1 stays in place.'),
 ('side','Two per flank','Two stations 27.7 mm apart straddle each shell seam. They fill the sampled side shadows without involving the eye.'),
 ('cliff','Two per caster quadrant','Eight boards look 25 degrees out from vertical. The minimum CAD clearance to a caster sweep is 9.84 mm. Narrow drops can still fall between fields.')]):
    y=94+i*128
    pic(k,380,y,168,116)
    title(565,y+22,h,343)
    note(565,y+45,336,t,11.7,5)
box(380,488,528,122,pale)
tx(395,510,'300 mm radius    /    1,440 upright targets',14,teal,True)
note(395,534,490,'Both C1 units miss 113 positions together. All 113 reach a candidate proximity field, even in the stated alignment screen. At 290 mm, 32 positions still fail that screen. This model cannot establish obstacle detection.',12,4)
tx(395,599,'The amber eye shows material color. No camera was used.',10,ink,True)
can.showPage()

begin(2,'Payload and cassette','Keep the tray low and the cassette independently supported')
pic('tray',32,92,397,257)
pic('draw',446,92,462,257)
title(32,375,'Tray inspection gauge')
title(446,375,'405 mm front withdrawal study')
note(32,398,390,'The removable green gauge checks a 106 × 78 × 40 mm space. A 70 mm load in that footprint hides 22 of 360 tested directions at 1 m. At 292 mm it also blocks 138 of 627 right-camera rays.',12,5)
note(446,398,450,'The bridge stays fitted. The cutaway shows the transfer endpoint only. A 5.905 kg modeled assembly includes the pack. Enlarged connector guards clash with the drawbar at +10 and +15 mm. No support-loss recovery is proven.',12,5)
box(32,472,876,138,pale)
title(48,499,'Why the 40 mm gauge is only a screening tool')
note(48,523,430,'The level model misses the 70 mm obstruction. Repeating the scan with height and slope errors reveals it. The lower challenge already loses 14 directions at 60 mm. Use an empty tray as the reference and reject any unverified load.',11.6,5)
tx(526,498,'RADIUS',10,ink,True)
tx(627,498,'350',11,navy,True)
tx(692,498,'500',11,navy,True)
tx(753,498,'1,000',11,navy,True)
tx(830,498,'2,000',11,navy,True)
for j,(h,v)in enumerate([('40 mm',[0,0,0,0]),('70 mm',[33,41,22,10])]):
    tx(526,524+24*j,h,12,ink,True)
    for xx,m in zip([627,692,753,830],v):tx(xx,524+24*j,str(m),13,orange if m else teal,True)
note(526,575,344,'Misses per 360 upright targets, folded arm, union of five beam-plane challenges per scanner.',10.5,2)
can.showPage()

begin(3,'Restraint and cost','The neck still needs an independent load path')
pic('neck',32,92,461,290)
title(32,410,'Workshop support only   /   7.511 kg')
note(32,433,447,'The green fixture provides separate support blocks and catches. The six M5 screws need access before the deck closes. Their solid receivers would intersect the vehicle posts. The fixture cannot travel on the robot.',12,5)
note(32,514,446,'A 0.20 mm offset consumes the pilot clearance. Qualify the host, cradle, load path and dynamic arrest using an independently restrained dummy before any transfer.',12,5)
band(32,561,461,'SEPARATE BENCH STOCK AND HARDWARE','$690.03    /    machining and external supports excluded')
box(515,92,393,519,pale)
title(532,122,'One head and stationary audio',364)
note(532,147,355,'Each scenario covers the same partial scope. Prices overlap the vehicle register. Select one comparison.',11.6,3)
for i,(k,v)in enumerate([('Pooled shop reference','$9,560.22'),('Matched stock, pooled finishes','$8,943.19'),('Separate finish lots, paid','$9,048.81'),('Same lots, nine owner panels','$8,901.18')]):
    yy=203+i*30
    tx(532,yy,k,11.7,navy)
    tx(815,yy,v,12,teal,True)
note(532,323,354,'Owner printing saves $147.63 against the matched paid finish plan. It uses 39.18 printer hours and 3.10 active hours, valued at zero for labor. Critical work stays with qualified shops.',11.6,5)
box(532,398,354,1,'#CEDCDF')
title(532,426,'Separate sensor increment',350)
note(532,451,354,'Seven Pololu 3415 boards and eight 3692 boards cost $250.41 at the observed tiers. Additional screws and nuts bring the partial to $255.05.',11.6,4)
note(532,523,354,'Nine custom mounts, panel work, wiring, protection, telemetry and qualification remain unpriced. The earlier two C1 units and depth camera stay separate.',11.6,5)
can.showPage()
can.save()
