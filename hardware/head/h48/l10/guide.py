"""Illustrated decision record from the L10 CAD and reviewed tables."""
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
c.setTitle('SPARK-1 | Stationary survey mounts and neck, L10-F')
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
    with Image.open(Path(sys.argv[2])/(name+'.png'))as im:
        im.save(stream,'JPEG',quality=95,subsampling=0,optimize=True)
    stream.seek(0)
    a=ImageReader(stream)
    u,v=a.getSize()
    k=min(w/u,h/v)
    c.drawImage(a,x+(w-u*k)/2,792-y-h+(h-v*k)/2,u*k,v*k)


def heading(i,t,h,lead):
    rect(0,0,612,6,teal)
    txt(38,35,'SPARK-1    /    S30 + L10-F',10,ink,True)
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
    para(51,701,s,504,728,10.3,12.6)


def note(x,y,h,s,w,end):
    txt(x,y,h,12,ink,True)
    para(x,y+18,s,w,end)


heading(1,'Stationary survey sensors','Sightlines below the moving eye',
        'The D455 looks forward under the orange cover. Each C1 sits 34 mm farther out on the revised shelf. Both scan planes pass below the folded arm and above the tray rim.')
img('park',38,135,292,516)
img('fore',338,135,236,204)
txt(338,357,'FRONT    /    +X',9,teal,True)
para(338,376,'Depth seat at Z720 mm. Optical axis 10 degrees down. C1 scan at Z529.8 mm.',233,406,10)
img('aft',338,416,236,174)
txt(338,608,'REAR    /    -X',9,teal,True)
para(338,627,'The second C1 scans at Z533.8 mm. Both scanner leads exit toward the body.',234,647,10)
hold('Rendered from registered solids',
     'The parked assembly retains the amber iris and centered camera. Eye disc shown open solely for inspection. Opaque closure and hard isolation required. Camera and scanners use dimensioned envelope models.')
c.showPage()
heading(2,'Rigid sightline screen','What a tall tray load obscures',
        'The diagrams show 360 upright targets at 1 m from the axle. A dot represents one target angle. Red marks a line blocked to both scanners, including the height and tilt challenges.')
def ring(load,x):
    y=262
    r=101
    t=next(row for row in rows('check/challenge.csv')if row['arm']=='fold'and row['load']==load and row['radius']=='1000')
    misses=set()
    for pair in t['body_degrees'].split():
        m=list(map(int,pair.split('-')))
        misses.update(range(m[0],m[-1]+1))
    rect(x-129,y-127,258,258,pale)
    for a in range(360):
        rad=radians(a)
        c.setFillColor(HexColor(red if a in misses else teal))
        c.circle(x-r*sin(rad),792-y+r*cos(rad),1.7 if a in misses else .81,fill=1,stroke=0)
    txt(x-17,y-111,'FRONT',8.5,ink,True)
    # Center symbols are schematic. Target azimuth is quantitative.
    rect(x-16,y-17,32,34,ink)
    rect(x-4,y-25,8,6,teal)
    rect(x-4,y+19,8,6,teal)
    rect(x+23,y-15,8,37,grey)
    rect(x+11,y-35,22,17,orange if load=='tall'else '#B2C2CD')
    txt(x-60,y+55,('40 mm cube'if load=='cube'else '292 mm tall load'),12,ink,True)
    txt(x-60,y+73,f"{len(misses)} / 360 blocked",10,red if misses else teal,True)
ring('cube',167)
ring('tall',445)
txt(38,417,'PAIRED SCANNERS     /     MISSED TARGETS OUT OF 360',9,teal,True)
for j,(name,values)in enumerate([('Radius from axle',['350 mm','500 mm','1,000 mm','2,000 mm']),('Empty or 40 mm cube',['0','0','0','0']),('Tall test block',['33','41','22','10'])]):
    y=442+24*j
    rect(38,y-15,536,22,pale if j!=1 else '#FFFFFF')
    txt(46,y,name,10,ink,True)
    for k,val in enumerate(values):
        txt(286+k*88,y,val,10,red if j and val!='0' else ink,True,True)
note(38,524,'Forward depth',
     'With the cover removed digitally, all four apertures clear the small load. The tall block intercepts 138 of 627 nominal right stereo rays. The cover intercepts every sampled ray when fitted.',250,648)
note(316,524,'Independent gaze',
     'A simulated right glance with a raised arm loses up to 49 of 153 exterior rays. The shoulder also obscures the folded pose. The stays prevent actual yaw. Center symbols above are schematic.',255,648)
hold('Clear samples do not establish protective coverage',
     'An empty tray still leaves 27 misses at 300 mm. Require independent person, edge, floor and overhead protection. No navigation, recording or elevator use is released.')
c.showPage()
heading(3,'Mounts and access','Service as a supported assembly',
        'The forward carrier comes away with its camera. Removing the D455 by reaching through the finished skin fails both rear tool paths. The four slot anchors also require a pre-skin sequence.')
img('module',38,135,264,276)
img('neck',310,135,264,276)
txt(38,430,'A    /    FORWARD CARRIER',9,teal,True)
txt(310,430,'B    /    NECK INTERFACE',9,teal,True)
note(38,453,'Disconnect before withdrawal',
     'Allow for a locking USB plug, independent strain relief and two fixed sensor feeds. The cover is displaced 54 mm for clarity. Fit both enclosure screws from behind the loose carrier. Each sensor needs a separate catch.',253,575)
note(310,453,'Gauge the integral bosses',
     'The two teal rails add 184 g. The narrow M8 thread screen gives 10.54 mm only when the threaded pilot carries load. The full pad alone gives 6.59 mm. Fasteners and plate are separated to show the stack.',257,575)
rect(38,592,536,54,pale)
txt(49,612,'LOWER ANCHORS FIRST',9.7,teal,True)
para(49,630,'The deck blocks all six later approaches. Keep the four stays and independent support in place.',517,647,10)
hold('No live or unsupported service',
     'The nominal cuts do not qualify locking, snap-back, material strength or reassembly. Verify actual tools, restraints, strain relief, power isolation and sensor alignment using contained fixtures before any service.')
c.showPage()
c.save()
