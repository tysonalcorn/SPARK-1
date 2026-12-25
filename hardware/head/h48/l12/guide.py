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
can=Canvas(str(root/'SPARK-1-L12-Review.pdf'),pagesize=(W,H),invariant=1,pageCompression=1)
can.setTitle('SPARK-1   /   L12     Stock stays and fixed ranging')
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
    tx(32,31,'SPARK-1    /    L12     +     G36',11,navy,True)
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


begin(1,'Parked head   /   geometry review','Four stock stays replace eight spliced halves')
pic('head',32,94,431,371)
pic('struts',477,94,431,371)
title(32,490,'Retained exterior and independent eye',429)
title(477,490,'The stationary load path',429)
note(32,512,425,'The pupil camera and 56-pixel iris share the same gimbal. The antenna, hood, drive and guards are unchanged. The clear shield is hidden to show the pupil. Teal identifies access panels. The mast tip sits 1,219.2 above floor level.',12,5)
note(477,512,425,'Four teal 12.7 square aluminum bars span Z883 to 980.7. The 152 by 222 center pattern stays fixed. Orange marks replacement screws. The cutaway omits guards, wiring and upper modules for clarity. The stays prevent yaw.',12,5)
band(32,565,286,'HEAD AND TWO RAILS','851 to 823 CAD records')
band(327,565,286,'PARKED MASS CHANGE','+6.55 g for 28 fewer pieces')
band(622,565,286,'ACCESS STATE','Detached and restrained only')
can.showPage()

begin(2,'Cost and access   /   conditional comparison','Shop time drives the one-off cost')
tx(32,111,'Where the original $8,901.18 goes',16,navy,True)
x=32
for i,(amt,color,label)in enumerate([(4896.61,navy,'Paid labor   $4,897'),(2258.90,teal,'Machine time   $2,259'),(1708.87,'#486487','Stock and buys   $1,709'),(36.79,orange,'')]):
    w=876*amt/8901.18
    box(x,128,w,42,color)
    if label:tx(x+11,154,label,12,white,True,w-14)
    x+=w
note(32,190,875,'The orange sliver covers $36.79 in profiling and owner running costs. Labor includes a 35% burden. The nine owner-finished panels still need about 39 printer hours. Prices in this comparison overlap other system budgets.',11,2)
title(32,244,'Same parked K10 neck on both sides',424)
title(477,244,'Assembly dependencies for review',425)
for i,(label,a,b)in enumerate([
 ('USD partial','Internal','External'),
 ('Existing stays, grouped work','8,420.10','9,854.65'),
 ('Less old process and hardware','-369.80','-506.38'),
 ('New bar and M3 caps','10.08','10.08'),
 ('New stay machining','178.44','213.33'),
 ('Eight countersunk screws, proxy','8.48','8.48'),
 ('Revised comparison','8,247.29','9,580.17')]):
    y=257+i*26
    box(32,y,426,25,navy if i in (0,6)else pale)
    for j,v in enumerate([label,a,b]):
        tx([41,298,378][j],y+17,v,11,white if i in (0,6)else ink,i in (0,6))
note(32,461,422,'The projected savings are $172.80 internally and $274.49 at published shop rates. The unpriced end screws retain the old $8.48 allowance. Rounded figures may not add exactly.',12,4)
note(32,531,422,'Keep the commercial turntable out. Its adapter crosses all four fixed guards and its fasteners lack deck support. No savings are assigned for unqualified board spacers.',12,4)
for i,(label,t)in enumerate([
 ('01    Base before rails','Support the base and crown independently on a captive bench fixture. M5 foot tools approach from below. Rails block all four installed paths.'),
 ('02    Crown before mast','The four M4 drivers need open access from above. A 0.10 mm seat shift forces surface overlap. Reject mismatched countersinks.'),
 ('03    Skin before guards','A short 2.5 AF key clears all 240 sampled poses with guards absent. Verify nut capture and at least 0.50 tip projection on each M3.'),
 ('04    Locked handoff','Do not remove a stay or release the fixture. Eye, rotary link, pitch retention, lower anchors and independent arrest need separate qualification.')]):
    y=269+i*84
    tx(477,y,label,13,teal,True)
    note(477,y+19,426,t,11.5,4)
can.showPage()

begin(3,'Fixed instrumentation   /   G36 interfaces','Closer front seams and a wider floor check')
pic('nose',32,94,320,194)
title(370,114,'Three short-range boards under the front shelf')
note(370,138,533,'Moving the bar from X194 to X181 and spreading the outer boards to Y ±23 puts the missed ±6.35° witnesses at 7.687° against a 9° limit. This comparison includes alignment and aperture allowances. The nearest side seam still has only 0.111° of modeled reserve.',12,5)
note(370,215,533,'At 300 mm radius, 0.01° samples around the front and both side seams show no remaining misses in this test. At 290 mm, 22 to 30 quarter-degree samples remain blind. Low objects and a loaded tray still need separate detection.',12,4)
pic('edge',32,301,419,149)
title(468,320,'Five downward stations per corner',437)
note(468,342,430,'Both front brackets seen from below. Orange marks the inferred optical windows. At X287 forward and X-267 aft, a 40° tilt from vertical carries the optical test line farther out. Twenty boards cost $256.60 before screws and cables.',12,5)
tx(468,424,'Front and aft share |Y| = 96, 133, 170, 207, 244.',12,teal,True)
band(32,461,286,'8° HALF-ANGLE    /    BOTH APERTURES','3.72 mm overlap at test line')
band(327,461,286,'7° HALF-ANGLE    /    BOTH APERTURES','3.72 mm gap returns')
band(622,461,286,'REVERSE    /    0.10 m/s AT 160 ms','41.14 mm modeled reserve')
note(32,538,872,'5,800 CAD rays clear. The reverse calculation assumes a full-width straight edge, 0.35 m/s² deceleration and an extra 10 mm allowance. At 0.15 m/s and 540 ms the model misses by 41.71 mm. Point samples cannot establish target detection, floor reflectance, cliff protection, reaction time or a safe travel speed.',12,4)
tx(32,602,'Keep sensors disabled until independence, exposure, coverage, brakes and privacy have been qualified.',12,orange,True)
can.showPage()
can.save()
