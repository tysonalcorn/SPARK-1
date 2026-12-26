"""Engineering sheets using local Cycles output. Inkscape 1.2+."""
import subprocess,html
from pathlib import Path
blue='#142c43';gray='#496173';orange='#EE7626';teal='#087668'
def rect(x,y,w,h,c):a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def label(x,y,s,px=25,c=blue,w='normal'):
 a.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{px}px" font-weight="{w}" font-family="DejaVu Sans">{html.escape(s)}</text>')
def put(file,x,y,w,h):
 a.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="{file}.png" preserveAspectRatio="xMidYMid meet"/>')
def init(n,title):
 global a
 a=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1840" height="1420">']
 rect(0,0,1840,1420,'#FBFAF7');rect(0,0,1840,8,orange)
 label(60,61,'SPARK-1    /    L25     +     HEAD HARDWARE     /     '+n,23,teal,'bold')
 label(60,131,title,52,blue,'bold')
 label(1464,60,'DIGITAL REVIEW ONLY',24,blue,'bold')
def end(file):
 rect(0,1350,1840,70,blue)
 label(60,1394,'No fabrication, lifting, power, motion or service release. Dimensions in mm. Colours show the intended finish.',23,'white')
 a.append('</svg>')
 f=Path('SPARK-1-L25-'+file+'.svg');f.write_text(''.join(a))
 subprocess.run(['inkscape',str(f),'--export-filename='+str(f.with_suffix('.png'))],check=True)
def scale(x,y,mm,px):
 rect(x,y,mm*px,5,blue);rect(x,y-7,4,16,blue);rect(x+mm*px-4,y-7,4,16,blue);label(x+mm*px+13,y+8,str(mm)+' mm',20)
init('01','The stationary head')
for x,f,k,title,sub in [(60,'bench_skin','01','Fitted panels','Amber LED iris around the shuttered camera'),(931,'bench_open','02','Inspection view','Covers and associated trim hidden for clarity')]:
 put(f,x,167,849,920)
 scale(x+30,1055,100,920/514)
 label(x,1140,k,28,teal,'bold');label(x+64,1140,title,32,blue,'bold')
 label(x,1183,sub,26,gray)
label(60,1257,'Same scale and viewpoint   /   300 × 300 grid   /   367.2 from grid underside to mast tip   /   6.927 kg including grid',25,blue,'bold')
label(60,1306,'Six fixed spacers carry the head. The projecting anchor screws require a separately rated foundation. The iris is a lighting study.',23,gray)
end('Table')
init('02','Panel access and the yaw joint')
put('engage',60,180,836,480);scale(83,637,50,836/355)
put('section',925,180,857,659);scale(951,814,25,857/201)
label(60,717,'A    /    Recessed pickup seats',31,blue,'bold')
for j,t in enumerate(['Two removable shoes engage a single panel.','Each backer has two permanent screw seats.','The central screws release after fixture support.']):label(60,774+j*41,t,25,gray)
label(925,898,'B    /    Moving cartridge study',31,blue,'bold')
for j,(c,t)in enumerate([(orange,'Rotating crown, skirt and output adapter'),(teal,'Fixed hoop on four through-bolted posts'),('#203b66','Ø80 × 84.2 actuator envelope with Ø18 feed')]):
 rect(932,933+42*j,15,23,c);label(965,953+42*j,t,24,gray)
label(60,956,'4 upright plates   /   190.55 g   /   6 h 57 min',27,teal,'bold')
label(60,1005,'PETG estimate includes support and brim.',24,gray)
label(60,1045,'External guide and fixture are unresolved.',24,gray)
rect(60,1102,1720,2,'#cad5d9')
label(60,1174,'The separate hoop limits travel in CAD. The modeled shock can overload its lip.',32,blue,'bold')
label(60,1237,'B shows a section through opposite posts. The stage still needs a motor seat, validated attachment, cable termination and safe stop.',23,gray)
label(60,1293,'A uses the stationary assembly. B is the separate vehicle comparison. Neither supports handling or powered rotation.',23,gray)
end('Service')
