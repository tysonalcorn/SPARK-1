"""Compose an offline engineering review from the rendered BREP plates, with standard PDF fonts."""
import sys
from pathlib import Path
import io
from PIL import Image
from reportlab import rl_config
rl_config.useA85 = 0
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader,simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
D=Path(__file__).resolve().parent
art=Path(sys.argv[1])
C=Canvas(sys.argv[2],pagesize=(612,792),pageCompression=1,invariant=1)
C.setAuthor('SPARK-1 engineering');C.setTitle('SPARK-1 | L8 head assembly review')
ink='#102C48';dark='#30475C';mint='#006D68';rust='#A53916';bg='#F1F5F6';amber='#EA6827'
def rect(x,y,w,h,c):C.setFillColor(HexColor(c));C.rect(x,792-y-h,w,h,stroke=0,fill=1)
def say(x,y,s,z=11,c=ink,b=False,r=False):
    f='Helvetica-Bold'if b else'Helvetica';C.setFont(f,z);C.setFillColor(HexColor(c))
    assert r or x+stringWidth(s,f,z)<594,s
    (C.drawRightString if r else C.drawString)(x,792-y,s)
def p(x,y,s,w=532,z=11,l=15,limit=747):
    for u in simpleSplit(s,'Helvetica',z,w):
        say(x,y,u,z,dark);y+=l
    assert y-l<=limit,(s[:32],y-l,limit)
    return y
def pic(tag,x,y,w,h):
    rect(x,y,w,h,bg)
    buf=io.BytesIO()
    with Image.open(art/(tag+'.png'))as im:im.save(buf,'JPEG',quality=94,subsampling=0,optimize=True)
    buf.seek(0)
    a=ImageReader(buf);u,v=a.getSize();k=min(w/u,h/v)
    C.drawImage(a,x+(w-u*k)/2,792-y-h+(h-v*k)/2,u*k,v*k)
def page(i,t,h,s):
    rect(0,0,612,6,mint);say(39,36,'SPARK-1    /    L8    +    S30',10,ink,True);say(573,36,t.upper(),10,mint,True,True)
    say(39,78,h,26,ink,True);p(39,103,s,530,11.4,15,limit=120)
    rect(39,752,534,.8,'#CEDDE0')
    say(39,771,'ENGINEERING REVIEW    /    KEEP ISOLATED AND RESTRAINED    /    NO PHYSICAL RELEASE',8.1,rust,True)
    say(573,771,'%02d   /   08'%i,9,ink,True,True)
    C.bookmarkPage(str(i));C.addOutlineEntry(h,str(i))
def row(y,num,h,s):
    say(39,y,num,11,mint,True);say(74,y,h,12,ink,True)
    return p(74,y+17,s,495,10.9,14.2)+14
def box(y,h,s):
    rect(39,y,534,61,'#FFF1E7');rect(39,y,3,61,amber)
    say(51,y+17,h,10.6,rust,True)
    p(51,y+33,s,507,10.25,12.8,limit=y+58)
def metric(x,y,t,unit):
    say(x,y,t,18,mint,True);say(x,y+15,unit,8.6,dark,True)
page(1,'Candidate assembly','Retaining the cheek screws','A thin keeper catches all four screws at the three-bar cheek. The closed-back panel, center camera and existing moving eye stay in place.')
pic('robot',39,139,278,395);pic('head',325,139,248,231);pic('web',325,378,248,156)
say(39,550,'Full S30 body with L8. Upper right, fitted badge. Below, the blind recess behind it. CAD colors show intent.',9.4,dark)
metric(39,588,'801','HEAD SOLIDS');metric(169,588,'4.969 kg','WITH RESERVE');metric(303,588,'18.34 g','PITCH MARGIN');metric(448,588,'0 g','ADDED MOVING MASS')
p(39,632,'The 97.994 g tool belongs in an independent fixture and adds no installed mass. A close catch, retention proof, fault protection and independent arrest remain open.',531,11.1)
box(682,'Design hold','Keep the assembled robot closed and supported. No fabrication, service, lifting, operation or recording is authorized. Eye, mast drive, neck and rotary repair remain workshop-only.')
C.showPage()
page(2,'01   /   Dimensions','At companion scale','Front elevation at 1:8 on US Letter at 100%. The 1.70 m height reference is illustrative. It is not a reach or safety study.')
k=72/25.4/8
base=732
rect(39,130,534,604,bg)
pic('scale',51,base-1259.6*k,795*k,1300*k)
rect(51,base+1,505,1,'#8297A1')
# Simplified human reference at exactly 1700 mm full height
x=461;top=base-1700*k
C.setFillColor(HexColor('#B0C4CB'));C.circle(x,792-top-34,34,stroke=0,fill=1)
for dx,dh,ww,hh in [(-17,59,34,31),(-58,79,116,205),(-51,212,102,110),(-49,292,42,170),(7,292,42,170),(-44,422,35,175),(9,422,35,175),(-58,582,50,1700*k-582),(8,582,50,1700*k-582),(-84,88,25,250),(59,88,25,250)]:
    C.roundRect(x+dx,792-top-dh-hh,ww,hh,min(12,ww/2,hh/2),stroke=0,fill=1)
say(478,top+37,'1.70 m',11,ink,True,True)
rect(336,base-1219.2*k,.9,1219.2*k,mint)
for height,label in [(1219.2,'Antenna  1219.2'),(1139.7,'Lid  1139.7'),(1054.7,'Lens  1054.7'),(875,'Deck  875'),(480,'Tray rim  480'),(0,'Floor  0')]:
    y=base-height*k
    rect(331,y,11,1,mint)
    side=height in (1219.2,1139.7,1054.7,875,480)
    say(326,y-3,label,9.3,mint,True,True)
say(54,159,'DIMENSIONS   /   mm',10,mint,True)
say(54,188,'48 inches',20,ink,True)
p(54,208,'Floor to mast tip. Roof hardware reaches 1141.35 mm. The camera is central in the pupil.',236,10.6,14.2)
rect(54,269,200*k,2,ink)
for a in (0,100,200):rect(54+a*k,266,1,8,ink)
say(135,273,'200 mm',9,ink,True)
C.showPage()
page(3,'02   /   Assembly review','Inspect the load path','The two views use the same camera and scale. The right view hides outer panels, covers and selected hardware for inspection. It does not represent a disassembly sequence.')
pic('head',39,142,263,251);pic('inside',310,142,263,251)
say(39,408,'C7B exterior',10,mint,True);say(310,408,'Eye, antenna base and spine supports',10,mint,True)
y=row(436,'01','Exchange the entire L3 set in CAD','Retain 1,257 body records. Replace 664 head and 112 shell records with 801 C7B solids. Preserve the world origin and all 16 F3 parts. The resulting 2,058 solids include stationary audio once.')
y=row(y,'02','Seat the metal supports','Two 36 x 292 x 10 plates sit at X ±62, Z865 to 875. Inspect M8 x 18 stations at X ±62 and backup M5 x 16 at X ±49, each at Y -136 and +138. Verify lands, pockets, preload and loss of any one fastener independently.')
y=row(y,'03','Keep the structural restraints intact','Preserve four B2 stays, the pitch lock, bearing retainers, shell registers and independent support. Check the wiring clearances before closure. There is no qualified recovery or lift route.')
box(682,'Parked CAD check','No overlap over 0.00001 mm³ in 118 candidate contacts between C7B and the body. This excludes internal joints, unsupported wiring, wear, load and other arm positions.')
C.showPage()
page(4,'03   /   Yaw and tilt','What blocks a complete turn','Continuous yaw is a design objective. The fitted stays bridge the rotating deck and the fixed base. The parked head stays locked.')
pic('drive',39,134,534,231)
say(39,380,'Support and drive section. The four corner stays and the pitch lock hold the model at neutral.',9.6,dark)
y=row(407,'01','Check the restraint before the external envelope','A hypothetical +0.25° yaw overlaps one upper stay and its lower half by 101.06 mm³. A separate +0.25° pitch overlaps the lock and lug by 1.86 mm³. Both axes stay inhibited.')
y=row(y,'02','Compare the folded arm at every azimuth','A radial and vertical bound gives at least 12.15 mm to the parked arm at neutral pitch. It falls to 6.22 mm at ±2° and 0.11 mm at ±4°. At ±5° the method cannot establish a positive gap. These bounds do not clear the internal restraints.')
y=row(y,'03','Reserve a dedicated rotary link','EM022-24GV is a candidate with one Gigabit channel, a power pair and six isolated signal contacts. Keep USB in the head. Verify continuous DC duty, terminations and heading on the output shaft. Provide independent arrest before redesigning restraint handoff.')
box(682,'Keep the axes locked','At a 30-to-120 tooth reduction, one motor angle reading is consistent with four head quadrants. Absolute output feedback, index checking and a stop independent of network commands are open.')
C.showPage()
page(5,'04   /   Camera and eye','Gaze and privacy','The separate camera sits at the center of the 56-pixel iris. The orange disc is a physical shutter. The three lamp positions below the lens are independent of the iris.')
for j,(tag,title)in enumerate([('open-view','01    Neutral'),('glance','02    +10° on both axes'),('closed-view','03    Shutter closed')]):
    x=39+j*180;pic(tag,x,142,174,175);say(x,333,title,10,mint,True)
p(39,355,'Front-stack CAD poses. Glazing hidden and amber assigned to the diffuser for identification. These views show the rigid optical target, with no simulated light, links or cable deformation.',532,10,13.4)
y=row(407,'01','Locate the lens in the shared frame','The candidate UB0234 faces +X at Y0 and Z1054.7. Its front plane is X176.5, 39.5 mm ahead of the gaze pivot. Verify a microphone-free variant and actual entrance pupil before qualifying the sight line.')
y=row(y,'02','Compare edge rays with the shutter open and closed','Nine gaze poses each use 153 rays over an assumed 105° horizontal field. At 0, 2 and 4 mm inset all pass open and meet the disc closed. At 5 mm the rim blocks 22 per pose. Pin interference begins at sampled -93° and +1°.')
y=row(y,'03','Isolate imaging before access','Check the J1 switched camera supply, J2 switch, direct J3 lamp feed and J4 inhibit. USB removal leaves J1 tethered. Verify opaque closure, visible indication and no back-feed. A dark lamp alone cannot confirm isolation.')
box(682,'Optical qualification remains open','Use an authorized chart-only bench to compare bare and guarded views for clipping, PWM bands and color flare. No capture without consent. Keep lower navigation sensors separate.')
C.showPage()
page(6,'05   /   Retraction fixture','Catch all four screws','The keeper uses two independent pickups, a sliding steel gate and a transverse lock. These are offboard parts for a proposed enclosed dummy study.')
pic('stack',39,137,534,225)
say(39,378,'From left, badge, core, slotted gate, well body and lid. Colors identify parts. Exploded spacing is illustrative.',9.3,dark)
pic('axis',39,400,192,191)
say(244,415,'Offboard stack   /   12 pieces',12,ink,True)
p(244,433,'Review the core through the gate face, both tabs through the body, the two M2 x 10 pickup heads in the wells and the lid retained by four M2.5 x 12 ties. Check the thin pocket floor and thread runout.',326,10.8,14.2)
say(244,514,'Six service holes',12,ink,True)
p(244,532,'The center pair reaches the pickups. The diagonal four reach the installed M2 x 8 screws. Gauge a straight 1.5 mm hex bit within Ø2.10. The lock uses a 2.5 mm hex and 5.5 mm socket within Ø10.',326,10.8,14.2)
p(39,620,'Keep the socket and locking nut in an enclosed catch. Verify the M3 x 55 bolt passes through both tabs and all three fixed guides. Confirm final nut engagement and loaded travel independently.',532,11.1,15)
box(682,'Never carry the head by this tool','The badge and keeper weigh about 107.55 g together. A separate holder must react the driver torque and retain the complete stack after one pickup fails. No proof load has been established.')
C.showPage()
page(7,'06   /   Service motion','Keep the gate locked on return','These inspection views omit the body and lid. Gold identifies the badge screws, green the keeper and orange the lock. The installed screws remain black.')
for j,(tag,title)in enumerate([('open','A    Open'),('caught','B    Captured'),('park','C    Locked')]):
    x=39+180*j;pic(tag,x,137,174,166);say(x,320,title,10,mint,True)
y=row(348,'A','Before release on the proposed inert replica','Require independent support, a closed catch and both captive pickups with 2.8 mm nominal engagement. Inspect the bars and blind web. The head, eye and all other fasteners remain seated.')
y=row(y,'B','Measure the thread handoff','The 0.70 mm steel gate turns +15° under all four heads at 1.60 ±0.05 mm lift. Require one full 0.4 mm pitch still engaged, with no pull load. The proposed worst stack leaves 0.55 mm. Verify by measurement, never turn count.')
y=row(y,'C','Lock while the badge remains seated','With the screws free, gate rise is 4.25 mm nominal. Verify both lock witnesses, a retained nut and all four tip depths before any travel. Keep the bolt installed through full reseating. Establish all four thread starts before rotating open.')
box(671,'Critical physical hold','The modeled turn gap can fall to 0.20 mm. Reject setback below 1.50 or guidance below 1.00 mm under load. The gate, thread profile, reaction fixture and secondary containment need physical proof.')
C.showPage()
page(8,'07   /   Release holds','Independent checks still required','The 100 mm separation is a CAD inspection position. Only the passive badge and external tool move along the cheek normal, 46° from the forward axis.')
pic('transfer',39,132,534,202)
say(39,349,'Fixed web at left. The tool keeps the four tips behind the joint for both directions of transfer.',9.6,dark)
y=row(375,'01','Verify production geometry and retention','Rework insert occupancy into qualified Ø3.2 pilots, 4.5 and 4.1 deep. Preserve 1.30 mm receiver ligament and 0.9 mm pickup floor. Re-slice and check supports. Reject loose trim, floor damage, probe access or any false locking witness.')
y=row(y,'02','Measure weight and bound faults','Weigh the 2,431.66 g pitch estimate with all wiring and finishing against 2,450 g. At an assumed 20 V, 0.15 ohm and 85% efficiency, a loss of limits draws 5.089 A versus 2.994 A protected. The 5 A catalogue path is unqualified.')
y=row(y,'03','Check audio without recording','Four stationary mic ports passed 36 straight probes. The speaker guard intercepted 82 of 197 samples. Verify acoustic loss and azimuth calibration. Four mute poles cannot independently break supply, two clocks and two data paths.')
box(679,'Read the evidence with its limits','The review includes 482 service comparisons, 1,024 tolerance combinations and ten print meshes. No powered tests, physical qualification or production release follow from the model.')
C.showPage();C.save()
from pypdf import PdfReader
pdf=PdfReader(sys.argv[2]);assert len(pdf.pages)==8
for i,a in enumerate(pdf.pages):
    s=a.extract_text();assert 'NO PHYSICAL RELEASE'in s and chr(0xfffd)not in s
    print(i+1,len(s))
