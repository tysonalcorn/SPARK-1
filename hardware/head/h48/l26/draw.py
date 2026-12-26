"""Draw evidence board from measured camera scales and actual jaw section contours."""
import json
from pathlib import Path
from xml.sax.saxutils import escape
A=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1840" height="1430" viewBox="0 0 1840 1430">']
navy='#152d45';slate='#455d6b';teal='#106c68';red='#a03c26';ivory='#f7f6f0';orange='#e47c37'
def box(x,y,w,h,c=navy): A.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def txt(x,y,s,n=24,c=navy,w='400',align='start'):
 A.append(f'<text x="{x}" y="{y}" style="font-family:DejaVu Sans;font-weight:{w};font-size:{n}px;fill:{c}" text-anchor="{align}">{escape(s)}</text>')
def line(x,y,X,Y,c=navy,width=2): A.append(f'<path d="M{x} {y} L{X} {Y}" stroke="{c}" stroke-width="{width}" fill="none"/>')
def img(file,x,y,w,h): A.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="{file}.png" />')
def scale(x,y,mm,f):
 box(x,y,mm*f,5);box(x,y-5,3,15);box(x+mm*f-3,y-5,3,15);txt(x,y-11,str(mm)+' mm',19,navy,'bold')
def dot(x,y,c):A.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{c}" stroke="#f7f6f0" stroke-width="2"/>')
box(0,0,1840,1430,ivory)
box(0,0,1840,9,orange)
txt(54,64,'SPARK-1    /    HEAD HARDWARE     +     L26',23,teal,'bold')
txt(1788,64,'DIGITAL STUDY     /     MOTION ON HOLD',22,red,'bold','end')
txt(52,131,'Keep the inspection head separate from the yaw trial',49,navy,'bold')
img('bench_skin',54,173,720,780);img('section',808,173,976,633)
box(75,191,330,46,teal);txt(90,222,'01    FIXED  /  INSPECTION',20,'white','bold')
box(826,191,395,42,red);txt(844,220,'02    REJECTED  /  SECTION',20,'white','bold')
scale(88,293,100,780/514);scale(846,775,50,976/322)
txt(54,1004,'6.927 kg with the 300 mm grid',32,navy,'bold')
txt(54,1045,'Same exterior as L25. Eight sleeves gain internal relief.',23,slate)
txt(54,1081,'Mast tip 367.2 mm above the grid underside. The light',23,slate)
txt(54,1115,'is simulated. The grid needs independent anchoring.',23,slate)
txt(54,1190,'Why the trial stops here',29,red,'bold')
txt(54,1230,'The brake has emergency data. Its gearing, fasteners',23,slate)
txt(54,1265,'and shaft retention remain unqualified. The keeper',23,slate)
txt(54,1300,'catches rigid lift but fails the impact calculation.',23,slate)
for x,y,c,s in [(823,843,'#203B66','80H motor'),(1084,843,'#934982','BFK551 brake'),(1390,843,'#0087B5','Rotary lead sleeve'),(823,883,'#E98930','Keeper and load pilot'),(1225,883,'#138777','Seat and yoke'),(1530,883,'#F04823','Brake shaft')]:
 dot(x,y-7,c);txt(x+20,y,s,22,navy,'bold')
txt(808,929,'7.396 kg head before the rotary body, leads and open mounting items.',23,navy,'bold')
txt(808,966,'The motor and brake show fit envelopes. Gear blanks overlap by',23,slate)
txt(808,999,'141 mm³. Separate ideal involute sectors test tooth clearance.',23,slate)
A.append('<defs><clipPath id="c"><rect x="808" y="1042" width="410" height="270"/></clipPath></defs>')
box(808,1042,410,270,'#e8eae6');A.append('<g clip-path="url(#c)">')
D=json.loads(Path('jaw-section.json').read_text())
for k,c in zip(D,[orange,'#258a7b','#318679','#ae7335','#456078']):
 d=''.join('M'+' L'.join('%.3f %.3f'%(808+(x-59)*8.9,1312-(z-924)*8.9)for x,z in v)+'Z'for v in D[k])
 A.append(f'<path d="{d}" fill="{c}" fill-rule="evenodd" stroke="{navy}" stroke-width="0.85"/>')
A.append('</g>')
txt(1250,1080,'03    Keeper section',27,teal,'bold')
txt(1250,1122,'Cut through one of eight M6 axes.',22,slate)
txt(1250,1156,'Nominal axial gap 0.35 mm each side.',22,slate)
txt(1250,1190,'All four caps interfere at 0.36 mm lift.',22,slate)
txt(1250,1230,'The jaws bypass the bearing. Both',22,slate)
txt(1250,1264,'load paths still share one plate.',22,slate)
scale(1250,1310,10,8.9)
line(54,1348,1784,1348,'#c3caca')
txt(54,1394,'Separate CAD configurations and scales    /    Mechanical fit only    /    No powered, fabrication or handling release',22,navy,'bold')
A.append('</svg>')
Path('SPARK-1-L26-section.svg').write_text(''.join(A))
