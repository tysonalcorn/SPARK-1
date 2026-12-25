"""Three original illustrated engineering review sheets. Regenerate from render.py outputs."""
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
can=Canvas(str(root/'SPARK-1-L13-Review.pdf'),pagesize=(W,H),invariant=1,pageCompression=1)
can.setTitle('SPARK-1   /   L13     Commercial rotary stage and retained optics')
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
    tx(32,31,'SPARK-1    /    L13     +     S36',11,navy,True)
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


begin(1,'Design comparison    /    Fixed-pack frame','A catalog turntable under the original eye')
pic('on',32,93,430,392)
pic('off',476,93,432,392)
title(47,113,'01    Skin on')
title(491,113,'02    Skin off')
tx(47,472,'Nominal head     /     315.8 collar OD',10,ink,True)
tx(491,472,'Front pupil     /     X176.5   Y0   Z1054.7',10,ink,True)
note(34,508,415,'The amber iris and camera share a two-axis gimbal. The opaque shutter and separate privacy light stay. The clear guard is hidden in both views to show the pupil.',11,3)
note(478,508,425,'The isolated assembly keeps the antenna, tilt carrier and axial Gigabit link. The deck is shown as two ribs. The chassis carries the microphone array and speaker.',11,3)
band(32,562,276,'MASS WITH PARKING HARDWARE','6.312 kg    /    +1.030 kg')
band(318,562,277,'HEAD PART RECORDS','823 to 745    /    16 nut seats')
band(605,562,303,'DISPOSITION','Parked study    /    Yaw obstructed')
can.showPage()
begin(2,'Service sequence    /    Fixture required','Install the collar before the moving platform')
pic('yaw',32,94,425,288)
pic('lock',470,94,438,288)
title(48,116,'A    Base and stage')
title(486,116,'B    Parked stack')
tx(46,365,'Teal housing    /    gold output    /    fixed motor below',10,ink,True)
tx(485,365,'Orange posts lock yaw    /    cover omitted',10,ink,True)
title(34,409,'Before closing the frame')
title(474,409,'Before fitting the crown')
note(34,433,400,'Load eight M5 slide nuts into the two open 20 mm ribs. The portal blocks both ends later. A short grip hits the motor twice. Check the 150 mm blade and split sleeve in an independent cradle.',11,4)
note(34,501,400,'The motor projects down to Z760.7. Its connector, cable bend and heat path still need space. Verify the four stage bolts and all eight rib seats before masking access.',11,4)
note(474,433,421,'The four covers clear a 420 mm vertical sweep before the platform. Sideways removal hits the torso. Close the six output bolts and four parking posts under separate restraint.',11,4)
note(474,501,421,'Form and test the 16 captive nut seats on detached panels. No installed long nut driver fits. A separate rated support and pitch arrest are required before fitting the upper unit.',11,4)
band(32,562,276,'NOMINAL STAGED TOOL STEMS','38 of 38 clear')
band(318,562,277,'SAME STEMS WITH HEAD COMPLETE','24 of 38 obstructed')
band(605,562,303,'REMOVAL','Workshop only    /    no lift credit')
can.showPage()
begin(3,'Decision    /    L13 comparison','Lower fabrication cost comes with a load penalty')
band(32,100,276,'GROUPED   /   REVISED STOCK','$6,155.44    versus    $8,247.29')
band(318,100,277,'EXTERNAL   /   STOCK HELD','$7,383.44    versus    $9,580.17')
band(605,100,303,'EXTERNAL   /   HIGH NEW WORK','$8,358.46    versus    $9,580.17')
note(32,176,868,'Choose one scenario. Head and fixed audio only. The USD estimates include the $209.56 drive pair and $11.96 fastener set. Existing robot orders overlap. New protection, output feedback, validated guards, assembly and several purchase prices remain open.',11.4,3)
box(32,226,876,1,'#CBD6DA')
for y,t0,a0,b0 in [
    (258,'01   Rotary flag','Two reconstructions of the bent trigger touch the M6 heads or washers at 84 and 68 of 360 angles.','Require supplier geometry and a compatible trigger. A short envelope clears the screws. No such option is confirmed.'),
    (346,'02   Support loss','The 2.755 kg rotating payload produces 121.56 N axial at 4.5 g, above the 120 N recommendation.','Single-post loss gives a negative edge pressure under adverse bending. Reject reliance on preload alone.'),
    (434,'03   Baseline limits','The core retains 56 iris pixels, 24 mast pixels and a stationary four-microphone array.','Keep the ring unpowered. Validate separate cutoffs, positive arrest and privacy isolation before considering motion.'),
    (522,'04   Survey limits','The folded assembly leaves 6 mm to the upper radial bound. A sensor can still miss a target at 298 mm.','A missed floor sensor leaves 33.28 mm uncovered. Two 140 ms scans exceed the reverse time allowance.')]:
    title(32,y,t0,201)
    note(241,y,286,a0,11.5,5)
    note(559,y,339,b0,11.5,5)
    box(32,y+60,876,1,'#D6DEDF')
tx(32,607,'Measure actual component fit, support loads, runout, stopping distance and clearances before reconsidering the decision.',11,orange,True)
can.showPage()
can.save()
