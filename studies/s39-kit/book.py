"""S40 illustrated review. No manufacturing dimensions. Run from the supplement directory."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader,simpleSplit
from pathlib import Path
from PIL import Image
import csv,math
def data(f):return list(csv.DictReader(open(f)))
p=canvas.Canvas('S40-review.pdf',pagesize=(792,612),invariant=1,pageCompression=1)
p.setTitle('SPARK-1 | S40 | S39 stationary torso review')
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
    text(32,32,'SPARK-1    /    S40     +     S39 CAD',11,N,True)
    text(760,32,tag.upper(),10,T,True,'right')
    text(32,70,title,25,N,True)
    text(32,92,desc,11,M)
    line(32,105,760,105,L)
    line(32,574,760,574,L)
    text(32,594,'DIGITAL REVIEW ONLY     /     NO FABRICATION, LOADING OR POWER',9,O,True)
    text(760,594,'S40    /    %02d   OF   08'%i,9,M,True,'right')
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
page(1,'Scope   /   comparison','Stationary torso fit review','Socially Perceptive All-Purpose Robot Kit    /    Rear-left CAD views at one scale    /    All dimensions in mm')
for i,cap in enumerate(['01   Independent frame','02   Holder and panel seats','03   Covers on']):
    x=32+245*i;tile('sequence',[0,1,3][i],x,117,238,268,283)
    text(x,404,cap,12,N,True)
note(32,435,'What the model contains','331 pieces across 22 lots. The frame stops at Z865. The 300 mm square base is a fixture plate. An inert teal gauge represents the controller.',350)
note(409,435,'What stays separate','The full 48-inch design retains the head, arm and tray. No upper module, pack, drive or electrical system belongs on this mock-up.',345)
end('Start at the support gate on page 2.','Even the partial frame can tip under a small push in the model. Review the anchor pattern, independent catch and every intermediate state before considering any workshop plan.')
page(2,'00   /   External support first','Two anchor patterns serve different purposes','Plan view from above    /    +X is front, +Y is robot left    /    Positive restraint and a separate catch are absent')
X=200;Y=293;K=1.03
r(X-150*K,Y-150*K,300*K,300*K,L)
for j in [-1,1]:
    r(X-110*K,Y-(125*j+10)*K,220*K,20*K,'#9FB8C6')
    for i in [-1,1]:
        x=X+130*i*K;y=Y-130*j*K
        circle(x,y,6.5,O);circle(x,y,3.8,W)
        x=X+62*i*K;y=Y-125*j*K;r(x-10*K,y-10*K,20*K,20*K,N);circle(x,y,4,W)
text(200,130,'+Y',10,T,True,'mid');text(360,297,'+X',10,T,True)
line(66,237,334,237,O);text(200,230,'260 between anchor centers',11,O,True,'mid')
line(136,338,264,338,N);text(200,356,'124 between posts',11,N,True,'mid')
text(200,307,'300 x 300 x 12.7 plate',12,N,True,'mid')
text(41,471,'Orange     Ø10.5 openings at X ±130, Y ±130',10,O,True)
text(41,488,'Navy         Post centers at X ±62, Y ±125',10,N,True)
note(399,133,'01    Trace the load through both planes','Post ends bear at Z208 on the two skids. Four M5 x 40 envelopes start below the plate. The outer openings reserve separate table anchors. Neither joint has a verified rating.',354)
note(399,229,'02    Compare one missing reaction','A hypothetical 100 N horizontal push at Z865 acts in the direction worst for each surviving point. Numbers below are axial tension demands in N, rounded up.',354)
tab(399,301,[156,98,102],[['State','Table','Post foot'],['Open frame','376','592'],['Torso, no dummy','376','593'],['With 2 kg dummy','378','597']],20)
note(399,408,'03    Stop if any path depends on friction','The open frame starts tipping near 12.3 N in an ideal free-standing screen. Require verified substrate, moment capacity, positive capture and separate restraint for parts during assembly and reversal.',354)
end('These are static demands only.','No capacity is assigned to a table, M5 thread, M8 comparison, catch, bracket or extrusion. Shock, prying, sliding, lateral shear and load sharing remain open. See results/support.csv.')
page(3,'01 - 05   /   Frame','The front rib has to remain accessible','Review the loose coupons on page 6 first. This diagram shows candidate assembly order in CAD.')
tile('sequence',0,32,118,262,337,306)
text(163,475,'Rear-left view   /   Z175.3 to 865',10,M,True,'mid')
note(318,134,'02    Identify the stock and drill datums','Four 657 posts, two 220 skids, six 230 ribs and six 104 beams. Mark +X and +Z. Keep the right rear post distinct. Levels center on Z218, 415 and 855.',427)
note(318,214,'03    Map the slide nuts before closing any end','28 angles include four heels. Each uses two M5 x 8 pairs. Reserve 36 extra slot nuts for tabs and holder. All 56 short Ø4.8 x 33 bit envelopes clear. Twelve 95 mm paths fail. Hands and ratchets remain unchecked.',427)
note(318,307,'04    Leave the rear middle rib out','Two front lugs face the rear slot of the +X rib at Y ±63, Z415. The M5 x 25 approach from behind is blocked after the rear rib closes. Two carrier nuts also need the top slot of that rear rib.',427)
note(318,395,'05    Reserve underside access','The four floor screws pass through the plate and skids. Gross post entry is 14. Nominal remaining depth is 4. A fixture has to support the loose plate and posts while all underside tools and fasteners remain accessible.',427)
end('Supplier mismatch blocks a hardware fit claim.','The 14060 drawing shows a 3 mm wall and 2 mm alignment tab. The current model uses 2 and 1.25 mm. Check a true mating section and the actual threads before accepting corner fit.')
page(4,'06 - 08   /   Controller carrier','Review the holder before the dummy enters','Orange fasteners in the actual CAD sections    /    Dimensions refer to the nominal review gauge')
tile('details',0,32,120,354,165);tile('details',1,404,120,355,165)
note(32,306,'06    Strap and upright off the frame','Four M4 x 12 approach from below at X18.6 and 28.4. The outer two tools foul the rail bolts if left until later. The separate lug holes are 9 off the M5 axis. Metal between the bores is 4.20 nominal.',350)
note(404,306,'06    Backing plate from the rear','Four M5 x 16 at Y ±63, Z446 and 510 seat in a 6 mm plate. Nominal recess is 0.10. A full Ø11.2 cone without a rim overlaps the dummy by 19.01 mm³ at each position.',350)
note(32,418,'07    Staged approach','The bare holder moves 332 from the rear, 7 high, then down 7. Two M5 x 10 enter the rear rib. Four more M4 x 12 enter the front lugs. All six late paths are blocked.',350)
note(404,418,'08    Supported gauge only','The 212 x 102 x 55 gauge ends against X8. Four M4 x 8 enter from the rear. Ø8 driver cylinders clear. Ø10.5 fails all four approaches. Keep the real controller off.',350)
end('Seat geometry is a stop condition.','A no-rim Ø8.96 M4 comparator hits both lugs at X28.4. Rear M5 tip allowance is 0.24 nominal. Require actual head forms, thread depths, positive support, torque data and a restrained rehearsal.')
page(5,'09 - 10   /   Removable skin','Each quarter has two captive stations','Panel paths use Z up and both station centers on X +62 at the front or -62 at the rear')
tile('details',2,32,119,355,166);tile('details',3,404,119,355,166)
note(32,306,'09    Two slot screws and one stop','Each of 16 tabs has a rear M4 stop and two M5 x 30 screws at Z ±9.5 relative to center. The Ø4 stop has 0.30 radial clearance. The slot screws have only 0.13. A 0.05 offset and 0.50° turn bind one screw per pair.',350)
note(404,306,'10    Captive M3 and clip','The model allows 4.25 pullback with 0.49 exit clearance and only 0.10 to the nearest clip. At 4.58 all 16 clips interfere. Support a panel independently throughout the 8 outward then 200 fore or aft removal study.',350)
tab(32,400,[182,202,155,189],[['Panel group','Seat centers Z','Pitch','Number of quarters'],['Lower, all sides','505 and 590','85','4'],['Upper, except rear right','637 and 733','96','3'],['Upper rear right','699 and 733','34','1']],22)
end('The 0.80 horizontal seam is nominal.','The 88 sampled removal poses omit real tools, hand space, thermal drift and panel twist. The special captive screw, clip, post web, thread and panel retention all need evidence.')
page(6,'01   /   Flashforge Creator 5 Pro','Five coupons precede any panel decision','OrcaSlicer 2.5.4    /    0.4 mm nozzle    /    0.20 mm Standard    /    PETG Pro    /    Single T0, 8 mm outer brim')
tab(32,122,[166,92,96,103,105,166],[['Mesh set','Jobs','Material','Time','Edge min','Use in comparison'],['Flat sections','2','14.19 g','0 h 30 m','62.98','Hole and clip detail'],['Upright sections','3','28.05 g','3 h 46 m','105.48','34 / 85 / 96 pitch'],['Upright quarters','8','923.64 g','28 h 20 m','36.15','Preferred study'],['Sideways quarters','8','4749.24 g','122 h 31 m','16.21','Same panels, alternate']],22)
for x,h0,pit in [(82,64,34),(175,115,85),(268,126,96)]:
    y=435-h0*1.34
    r(x-19,y,38,435-y,L)
    for dz in [15,pit+15]:
        circle(x,435-dz*1.34,5,N);circle(x,435-dz*1.34,2,W)
    text(x,458,str(pit)+' pitch',10,N,True,'mid')
text(177,483,'Rear seat sections   /   schematic',10,M,True,'mid')
note(350,265,'Match layer direction at the seat','The three upright sections come from the panel solids with matching layer phase. Each is 30 wide and just 2.70 thick. Separately assess stability, support removal, hole ovality, keeper action and layer separation.',396)
note(350,363,'Compare like for like','Upright panels plus all five coupons total 965.88 g. With 20% process allowance the one-color study needs two 1 kg spools. Do not add the sideways set. Edge values exclude the start purge and toolhead motions.',396)
end('Offline slicing establishes a path only.','The profile starts a purge at the plate boundary. Keep the exact plate, tool and dock sweep, brim adhesion, heat, distortion, support removal and measured coupon fit on hold. Machine files are excluded.')
page(7,'Boundary   /   Head studies','The head has no approved seat here','The torso stops at Z865. Both head studies require different metal interfaces and independent external capture.')
sub(32,136,'Plan schematic    /    L17 only')
r(32,151,320,247,B)
# Top view with Y to the right, X upwards.
def station(x,y):return 108+y*.37,273-x*.52
def zone(x0,y0,x1,y1,c):
    u,v=station(x1,y0);a,b=station(x0,y1);r(u,v,a-u,b-v,c)
zone(-135,-135,135,135,L);zone(-203,178,203,612,'#C9DDDD')
for i in [-1,1]:
    for j in [-1,1]:
        circle(*station(62*i,125*j),6,N);circle(*station(62*i,78*j),4,O)
    for lo,hi in [(-132,132),(133,535)]:
        line(*station(i*76,lo),*station(i*76,hi),T,3)
text(108,277,'S39',10,N,True,'mid');text(257,277,'Receiver',10,N,True,'mid')
line(108,303,256,303,O,1.5);line(256,303,247,298,O,1.5);line(256,303,247,308,O,1.5)
text(185,340,'400 along +Y',10,O,True,'mid')
text(45,388,'Navy posts     Orange ties     Teal guide paths',10,M,True)
note(32,424,'A separate foundation is essential','Receiver span Y178 to 612 with top Z946.425. The two rails and the moving load need their own independent arrest and restraints.',320)
note(378,136,'L16    Four stays, six anchors','At Y -125 the proposed anchors straddle the edges of both posts. Two clash with crossmembers. There is no proven top engagement on the other two posts.',370)
note(378,223,'L17    Four new posts and two new ribs','All eight anchor or tie envelopes intersect original metal. Six replacements and early anchor insertion precede guide closure in the study. All 16 later anchor access tests fail.',370)
note(378,318,'Transfer is blocked','A 0.01 mm receiving rail rise intersects the runner at mid-transfer. Losing an entire support row removes moment restraint. The nominal 599-body motion does not establish safe support.',370)
note(378,413,'Compare external demands separately','The 5.5 kg challenge at 4.5 g per axis gives 225.65 N m at the bench per horizontal axis. A single-axis 100 N screen on the torso cannot qualify that event.',370)
end('No lifting or service approval.','The receiver, independent catch, restraints, anti-runback, docking alignment, qualified slide and drive remain open. Neither L16 nor L17 is included in the torso materials.')
page(8,'Decision   /   Scope and cost','What the review can settle','Source-linked comparisons in the register are partial USD references. The vehicle register remains separate.')
tab(32,128,[223,99,406],[['Reference group','USD','Content and exclusions'],['R1 / R2 / R3 / S4','168.52','Profiles, 28 angles, 56 screw-and-nut sets and 36 extra nuts'],['Supplier cuts','9.00','Three supplier cuts. Eighteen local cuts remain separate.'],['Stock comparisons','398.81','Five blanks for plate, blocks, holder and lugs'],['Limited subtotal','576.33','Before machining, other hardware, fixture, protection and freight'],['Separate PETG scenario','43.98','Two 1 kg spools at 21.99. No verified yield or color match.']],23)
note(32,303,'First decision    /    actual supplier section','Verify rail throat, tab projection, corner flange, sliding nut and countersinks against the supplied drawings. Resolve stock undersize before a machining or fastener decision. Keep independent anchorage as a prior gate.',347)
note(408,303,'Separate vehicle    /    keep parked','The revised holder clears nominally. At 0.60° roll the service gauge strikes adjacent metal. The battery bridge has crossed threads, and jacketed cables hit the guard. No installed restraint or mobile drive is qualified.',348)
note(32,415,'Independent replay','The manifest maps each body to a lot and review stage. Start with the contents and quantity checks, then compare the actual seated, blocked and tolerance cases. Preserve all adverse examples.',347)
note(408,415,'Mission retained','The future head, tray, arm, approved USB-C connection and authorized multi-floor survey require independent motion, passage, power, privacy and export evidence. No site operation or software is part of this study.',348)
end('Build status     /     HOLD','Digital fit evidence only. Neither the staged order nor any price is an instruction to print, order, assemble, charge or operate. Record supplier and fixture evidence before any physical decision.')
p.save()

