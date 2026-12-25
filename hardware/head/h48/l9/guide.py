"""Illustrated decision record from the L9 CAD and reviewed tables."""
from pathlib import Path
import io,csv,sys
from decimal import Decimal as D
from math import radians,cos,sin
from PIL import Image
from reportlab import rl_config
rl_config.useA85=0
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader,simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth

folder=Path(__file__).resolve().parent
c=Canvas(sys.argv[1],pagesize=(612,792),pageCompression=1,invariant=1)
c.setAuthor('SPARK-1 engineering')
c.setTitle('SPARK-1 | Head review, L9 and S30')
ink='#142C47'
teal='#006F6C'
red='#963A12'
orange='#F76C31'
grey='#354F65'
pale='#F1F5F6'


def rows(path):
    with (folder/path).open()as f:return list(csv.DictReader(f))


def rect(x,y,w,h,t):
    c.setFillColor(HexColor(t))
    c.rect(x,792-y-h,w,h,fill=1,stroke=0)


def txt(x,y,s,z=11,col=ink,bold=False,right=False):
    f='Helvetica-Bold'if bold else 'Helvetica'
    width=stringWidth(s,f,z)
    assert x-width>=34 if right else x+width<=578,(s,width)
    c.setFont(f,z)
    c.setFillColor(HexColor(col))
    (c.drawRightString if right else c.drawString)(x,792-y,s)


def para(x,y,s,w,end,z=10.7,lead=14.5):
    for line in simpleSplit(s,'Helvetica',z,w):
        txt(x,y,line,z,grey)
        y+=lead
    assert y-lead<=end,(s,y-lead,end)


def img(name,x,y,w,h):
    rect(x,y,w,h,pale)
    stream=io.BytesIO()
    with Image.open(folder/'figures'/(name+'.png'))as im:
        im.save(stream,'JPEG',quality=95,subsampling=0,optimize=True)
    stream.seek(0)
    a=ImageReader(stream)
    u,v=a.getSize()
    k=min(w/u,h/v)
    c.drawImage(a,x+(w-u*k)/2,792-y-h+(h-v*k)/2,u*k,v*k)


def heading(i,t,h,lead):
    rect(0,0,612,6,teal)
    txt(38,35,'SPARK-1    /    S30 + L9',10,ink,True)
    txt(574,35,t.upper(),10,teal,True,True)
    txt(38,75,h,25,ink,True)
    para(38,101,lead,535,119,11.3)
    rect(38,750,536,1,'#C7D4DC')
    txt(38,770,'REVIEW ONLY    /    KEEP CLOSED, RESTRAINED AND ISOLATED    /    NO PHYSICAL RELEASE',8.1,red,True)
    txt(574,770,'0%d   /   03'%i,9,ink,True,True)
    c.bookmarkPage(str(i))
    c.addOutlineEntry(h,str(i))


def hold(t,s):
    rect(38,666,536,68,'#FFF1E7')
    rect(38,666,3,68,orange)
    txt(51,685,t,11,red,True)
    para(51,703,s,504,724,10.5,13.5)


def note(x,y,h,s,w,end):
    txt(x,y,h,12,ink,True)
    para(x,y+18,s,w,end)


heading(1,'Stationary support','Access below the eye',
        'Four sliding covers expose the deck screws while the dome, independent gaze, centered camera and flexible antenna keep their positions. The current support fixes the head in place.')
img('park',38,136,255,311)
img('door',301,136,273,143)
img('seat',301,287,273,160)
para(38,463,'Registered CAD. The cutaway highlights removable sections in teal and deck fasteners in orange. The clear eye guard is hidden. The iris is illustrative and the optical model shows the open disc.',535,481,9.8,13)
for x,m,t in [(38,'5.061 kg','HEAD WITH RESERVE'),(187,'+91.53 g','HEAD CHANGE'),(317,'18.34 g','PITCH MARGIN'),(448,'2,098','OCCURRENCES')]:
    txt(x,514,m,18,teal,True)
    txt(x,529,t,8.4,grey,True)
note(38,560,'Four stations, eight paths','All eight driver gauges hit closed guards. The four cover openings clear the same gauges. The 220 modeled access checks include 20 intended obstructions. A real tool holder and the wiring still need clearance.',254,651)
note(316,560,'Restraint comes first','The proposed lower catch can reach its lands only with covers removed. It cannot support that first step. A rated stand must hold both directions, react tool torque and contain fragments before any access.',254,651)
hold('Stop at the parked configuration','Keep every stay and the pitch lock. No home service, lifting, fabrication or powered work. Physically isolate the power and data paths, close both shutters and hard-mute the microphones.')
c.showPage()
heading(2,'Fit and retention','Two joints need separate proof',
        'The cover screws retain light trim. The M8 and M5 pair below them carries deck loads. Removing an obstruction for the tool does not establish strength in either joint.')
img('latch',38,136,350,183)
img('pair',396,136,178,183)
para(38,335,'Sectioned review samples. Left, one M3 receiver, driver tunnel and two transverse pins. Right, a relieved washer above the deck and integral pilot below. Spacing is exploded. All dimensions in mm.',536,350,9.7,13)
note(38,378,'01   Cover retention','Two M3 × 16 screws per door. A 9.90 to 10.30 pullback leaves 0.75 minimum setback at the tips. Pins limit escape. An independent holder must also prevent the screws from sliding back toward the inserts.',252,477)
note(316,378,'02   Access and return','Study front or rear entry along X, with the handle 14° to 30° outward. The inward swing hits the guard. The M8 and washer transfer assumes they leave first. Loaded reaction, positive grip and return remain unproven.',255,477)
rect(38,490,536,28,ink)
for x,s in [(49,'Tolerance case'),(229,'Tip inset'),(345,'Usable M8'),(459,'Usable M5')]:
    txt(x,508,s,10,'#FFFFFF',True)
threads=rows('cad/threads.csv')
for i,key in enumerate(['broad','screened']):
    y=518+i*27
    rect(38,y,536,27,pale if not i else '#E5EFEE')
    def least(size,k):
        return min(float(r[k])for r in threads if r['spec']==size+' '+key)
    for x,s in [(49,'Broad' if not i else 'Screened intake'),(229,'%.2f / %.2f'%(least('8','tip_inset'),least('5','tip_inset'))),
                (345,'%g'%least('8','usable')),(459,'%g'%least('5','usable'))]:
        txt(x,y+18,s,10.4,ink,True)
para(38,590,'Tip inset lists M8 then M5. The 1.60 washer resolves flush M8 tips but shortens engagement. A comparison for a 10.9 M8 in the reference aluminum calls for 12.8, exceeding the 10 mm plate. Require a measured alloy and full thread profile, preload retention and single-loss proof. No torque rating follows.',533,647)
hold('Process check at layer height 0.20','Of 520 geometric sections, 102 flag material beyond the prior layer allowance. The widest ledges occur at Z8.5. Verify support removal and insert retention before any manufacturing decision.')
c.showPage()
heading(3,'Coverage and pricing','What the service model leaves open',
        'The eye looks forward. The body depth shutter faces the other way. At every sampled height the laser loses the forward sector, including the straight-ahead ray.')
rays=[r for r in rows('survey/laser.csv')if r['z']=='637.8']
assert len(rays)==360 and sum(r['first']!='-' for r in rays)==148
rect(38,135,220,207,pale)
for r in rays:
    a=radians(int(r['azimuth_deg']))
    c.setStrokeColor(HexColor(teal if r['first']=='-' else orange))
    c.setLineWidth(1.45)
    c.line(148-49*sin(a),792-236+49*cos(a),148-73*sin(a),792-236+73*cos(a))
txt(169,152,'+X FRONT',8.4,ink,True,True)
txt(126,236,'148 / 360',11,ink,True)
txt(127,249,'BLOCKED',8.3,red,True)
txt(91,329,'Orange marks blocked rays',9,grey)
note(276,149,'Body coverage','At Z637.8, the yoke blocks 113 directions, the folded arm 21 and the side skin 14. The same count holds at ±2 mm. All 1,881 depth and color rays toward the shutter hit it. Require independent forward and near-floor protection.',293,244)
note(276,263,'Eye alignment','All 1,377 sampled outer rays clear. Inside the eye, a 5 mm pupil inset clips 22 of 153 directions per pose. Verify real optics, calibrated exposure timing, privacy and the moving harness.',292,341)
txt(38,371,'S30 head and neck estimate',14,ink,True)
data=rows('bom/S30.csv')
usd=[r for r in data if r['currency']=='USD']
stock=[r for r in rows('bom/stock.csv')if r['currency']=='USD'and r['scope']=='S30']
for i,(label,amount) in enumerate([
    ('USD price coverage','%d of %d rows'%(len(usd),len(data))),
    ('Installed share of those offers','$%.2f'%sum(D(r['extended_price'])for r in usd)),
    ('Whole packs for those rows','$%.2f'%sum(D(r['stock_cost'])for r in stock)),
    ('Separate stationary audio and sensor study','$565.15')]):
    y=384+i*29
    rect(38,y,536,29,pale if not i%2 else '#E5EFEE')
    txt(50,y+19,label,11,ink)
    txt(560,y+19,amount,11,teal,True,True)
para(38,519,'Snapshot reviewed 2026-12-25. Seven USD head prices are undated. Both modeled converters are 5 V, leaving 12 V pitch unresolved. The mast kit was listed out of stock. Do not sum S30, L9, stock offers or body references. The missing prices remain open.',531,560,10.6)
note(38,585,'Rotary connection','One EM022-24GV Ethernet channel and a dedicated DC pair. No PoE. The 18 V fault demands 5.710 A. Retain the absent bridge pending independent trips and hot-turn proof.',255,656)
note(316,585,'Mechanical limits','A solid overlap remains at +1° yaw despite a zero Boolean result. The cheek lock also misses by 0.12 mm at the low lift. Neither is a usable operating limit.',255,656)
hold('Evidence guide','Use the adjacent BOM tables for exact quantities, source links and exclusions. See access.md for staged fit checks, then review restraint, power and survey evidence before changing the baseline.')
c.showPage()
c.save()
