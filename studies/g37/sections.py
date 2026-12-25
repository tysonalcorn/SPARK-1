"""Original CAD sections computed from Revision B local solids."""
from pathlib import Path
import csv,sys,zipfile,io
import cadquery as cq
from html import escape
src=Path(sys.argv[1])
cq.Shape._bool_op.__defaults__=(False,)
ink='#132e44'
slate='#577081'
dark='#0b2538'
teal='#007367'
orange='#df742a'
gold='#f8c573'
pale='#d9e6eb'
paper='#f0f5f7'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1190" height="838" viewBox="0 0 1190 838" role="img"><title>G37 B. A battery cassette in the two supports and a separate parking lock in the pull strap. CAD study only.</title>']
def rect(x,y,w,h,c,r=0):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}"/>')
def text(x,y,t,z=16,c=ink,w=400):
    s.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{z}" font-weight="{w}" fill="{c}">{escape(t)}</text>')
def line(x,y,u,v,c):
    s.append(f'<path d="M{x},{y} L{u},{v}" stroke="{c}" fill="none" stroke-width="1.5"/>')
with zipfile.ZipFile(src/'revisionB.zip')as z:
    rows=[r for r in csv.DictReader(z.read('revisionB.csv').decode().splitlines())if r['view']=='received']
    solids=cq.Shape.importBrep(io.BytesIO(z.read('received.brep'))).Solids()
def color(k):
    if k=='A30':return '#adcce1'
    if k=='isolation':return pale
    if k.startswith(('riser_','cage_','cap_R','cap_L','sole_','stud_')):return orange
    if k.startswith(('tongue','rest','pillar_','serpentine')):return teal
    if k.startswith(('park_down','axial_keep','cross_down','follower','collar')):return gold
    if k.startswith(('fixture','ground','stage_boundary')):return pale
    return '#8da2b2'
def draw(axis,at,ox,oy,scale,keep=None):
    plane=cq.Face.makePlane(2000,2000,(at,0,250) if axis==0 else (710,0,at),
                    (1,0,0)if axis==0 else(0,0,1))
    for r,q in zip(rows,solids,strict=True):
        k=r['id']
        if keep and k not in keep:continue
        box=list(map(float,r['bounds'].split()))
        if not box[axis]<at<box[axis+3]:continue
        d=''
        for wire in q.intersect(plane).Wires():
            pts=wire.sample(.015)[0]
            if len(pts)<3:pts=[v.Center()for v in wire.Vertices()]
            for j,p in enumerate(pts):
                x,y=(p.y,p.z)if axis==0 else(p.x,p.y)
                d+=('M'if j==0 else'L')+f'{ox+x*scale:.2f},{oy-y*scale:.2f}'
            d+='Z'
        if d:s.append(f'<path fill="{color(k)}" stroke="{ink}" stroke-width=".85" fill-rule="evenodd" d="{d}"><title>{escape(k)}</title></path>')
rect(0,0,1190,838,paper)
rect(0,0,1190,92,dark)
text(30,36,'SPARK-1    /    G37 B',18,gold,700)
text(30,72,'How the cassette is supported and parked',29,'white',700)
text(903,55,'INERT CAD REVIEW ONLY',16,gold,700)
rect(22,112,553,587,'white',12)
rect(591,112,577,587,'white',12)
text(42,148,'01   Load paths',23,ink,700)
text(42,174,'Received position  ·  X = 363 mm',15,slate)
draw(0,363,298,594,1.12)
for x,c,t in [(43,teal,'Center blade'),(215,orange,'Side catches'),(382,'#adcce1','Pack envelope')]:
    rect(x,651,17,17,c,3)
    text(x+25,665,t,14,ink,600)
text(612,148,'02   Captive parking pin',23,ink,700)
text(612,174,'X = 681 mm  ·  Hole in strap at full extension',15,slate)
s.append('<defs><clipPath id="window"><rect x="606" y="185" width="319" height="316"/></clipPath></defs><g clip-path="url(#window)">')
draw(0,681,781,1254,2.65,{'portal','barrel_cap','park_down','cross_down','serpentine'})
s.append('</g>')
text(931,259,'Keeper',17,ink,700)
text(931,281,'Checks pin depth',14,slate)
line(921,267,878,347,slate)
text(931,355,'Ø6 pin',17,ink,700)
text(931,377,'34 mm travel',14,slate)
line(921,364,837,383,slate)
text(931,445,'Pull strap',17,ink,700)
text(931,467,'12 mm thick',14,slate)
line(921,453,840,450,slate)
text(615,544,'03   Closed index track  ·  Z = 304 mm',17,ink,700)
draw(2,304,650-617*.67,609,.67,{'portal','serpentine','park_down','follower'})
text(615,665,'27 runs × 15 mm. A second pin holds the final position.',15,slate)
rect(22,716,1146,99,dark,10)
text(43,753,'The catches share a foundation requirement. The lock shares a drawbar.',20,'white',700)
text(43,787,'The model gives neither a rated impact capacity nor permission to handle a live battery.',17,pale)
s.append('</svg>')
(src.parent/'station.svg').write_text('\n'.join(s)+'\n')
