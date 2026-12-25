"""Station sections taken from original BREP solids. Rendered as static SVG."""
from pathlib import Path
import csv
import sys
import zipfile
import io
import cadquery as cq
src=Path(sys.argv[1])
out=Path(sys.argv[2])
navy='#102c43'
green='#057565'
orange='#e37934'
grey='#cbd8de'
off='#f5f8f8'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="730" viewBox="0 0 1140 730" role="img"><title>G36 battery transfer. Primary blade and separate catch channels.</title><rect width="1140" height="730" fill="#f6f8fa"/>']
def rect(x,y,w,h,c):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="6"/>')
def label(x,y,t,size=17,c=navy,bold=400):
    s.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{size}" font-weight="{bold}" fill="{c}">{t}</text>')
def tone(k):
    if k=='A30':return '#ccdfed'
    if k.startswith('cage'):return orange
    if k.startswith('datum'):return grey
    if k.startswith('bed'):return green
    if k=='isolation':return '#eef3f3'
    return '#586e81'
def section(tag,axis,cut,ox,oy,scale):
    plane=cq.Face.makePlane(1700,1700,(cut,0,290)if axis==0 else(250,0,cut),(1,0,0)if axis==0 else(0,0,1))
    with zipfile.ZipFile(src/'station.zip')as z:
        rows=[r for r in csv.DictReader(z.read('station.csv').decode().splitlines())if r['view']==tag]
        solids=cq.Shape.importBrep(io.BytesIO(z.read(tag+'.brep'))).Solids()
    for r,q in zip(rows,solids,strict=True):
        k=r['id']
        b=[float(v)for v in r['bounds'].split()]
        if not b[axis]<cut<b[axis+3]:continue
        g=q.intersect(plane)
        d=''
        for w in g.Wires():
            pts=w.sample(.03)[0]
            if len(pts)<3:pts=[v.Center()for v in w.Vertices()]
            for i,p in enumerate(pts):
                x,y=(p.y,p.z)if axis==0 else(p.x,p.y)
                d+=('M'if i==0 else 'L')+f'{ox+x*scale:.2f},{oy-y*scale:.2f}'
            d+='Z'
        if d:s.append(f'<path fill="{tone(k)}" stroke="{navy}" stroke-width=".85" fill-rule="evenodd" d="{d}"><title>{k}</title></path>')
rect(0,0,1140,92,navy)
label(36,33,'SPARK-1     /     G36      •      STATIONARY SERVICE STUDY',15,'#f6ac6a',700)
label(36,71,'Where the cartridge load goes',31,'white',700)
for x,c,t in [(35,green,'Primary blade'),(260,orange,'Independent catches'),(559,grey,'Bench boundaries'),(830,'#ccdfed','Sealed pack envelope')]:
    rect(x,109,23,18,c)
    label(x+31,124,t,16)
for x,title,sub in [(26,'A   /   Received','X 370 mm    •    405 mm travel'),(580,'B   /   Primary blade removed','X 225 mm    •    185 mm travel')]:
    rect(x,145,534,312,'white')
    label(x+16,173,title,20,navy,700)
    label(x+16,194,sub,15)
section('captured',0,370,293,706,1.44)
section('core_loss',0,225,847,706,1.44)
label(199,296,'4.50 kg allocation',17,navy,600)
label(753,296,'4.50 kg allocation',17,navy,600)
label(43,440,'Blade 0.30 mm below the on-board slide plane.',16)
label(598,440,'Catch surfaces 0.50 mm below that plane.',16)
rect(26,472,1088,204,'white')
label(46,501,'C   /   Plan section',20,navy,700)
label(46,526,'Z 241 mm  •  at dock',15)
label(46,556,'Each orange channel',16)
label(46,578,'has its own outboard',16)
label(46,600,'mounting interface.',16)
label(46,645,'Forward  +X   →',17,green,700)
section('at_dock',2,241,496,573,.73)
label(38,708,'Direct CAD sections  •  No foundation rating, impact test or service authorization. Keep the gates secured.',17,navy,600)
s.append('</svg>')
out.write_text('\n'.join(s)+'\n')
