"""R47 independent OCCT checks. Run from review folder with CadQuery 2.7. No powered testing."""
import io,hashlib,zipfile,csv,math
from pathlib import Path
import cadquery as cq
from functools import lru_cache
from collections import Counter
p=Path('inputs/SPARK-1-L21-review.zip')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86'
Z=zipfile.ZipFile(p)
def rows(n):return list(csv.DictReader(io.StringIO(Z.read(n+'.csv').decode())))
def unpack(n):
    z=zipfile.ZipFile(io.BytesIO(Z.read(n+'.zip')))
    names=z.read('order.txt').decode().splitlines()
    bodies=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    assert len(set(names))==len(names)==len(bodies)
    return dict(zip(names,bodies))
@lru_cache(None)
def box(shape):
    b=shape.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def vol(a,b):
    u,v=box(a),box(b)
    if any(u[i]>=v[i+3]-1e-6 or v[i]>=u[i+3]-1e-6 for i in range(3)):return 0
    return sum(abs(s.Volume())for s in a.intersect(b).Solids())
def axis(x,y,z1,z2,r):
    return cq.Solid.makeCylinder(r,abs(z2-z1),(x,y,min(z1,z2)))
def report(n,header,records):
    with open(n+'.csv','w',newline='')as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split()+['release'])
        for r in records:w.writerow(list(r)+[0])
I,H,D=(unpack(n) for n in ('integration','head','desk'))
print('Reimported',len(I),len(H),len(D))
assert (len(I),len(H),len(D))==(1962,715,606)
print('Shared',len(set(I)&set(H)),len(set(D)&set(H)))
groups={r['id']:r['group']for r in rows('mass')}
assert set(groups)==set(H)
post={k for k in I if '-U24_neck' in k}
body=set(I)-set(H)
rails={k for k,g in groups.items()if g in ('support','collar foot')}
bridge={k for k,g in groups.items()if g=='bridge'}
assert len(post)==6 and post<=body
records=[];ref={(r['id'],r['case']):int(r['hits'])for r in rows('access')}
for phase,targets,scene in [('stay',sorted(k for k in rails if 'M5' in k),rails),('post',sorted(post),rails|body),('tie',sorted(k for k in bridge if 'M5' in k),rails|body|bridge)]:
    for k in targets:
        x,y,z,X,Y,Z1=box(I[k])
        x,y=(x+X)/2,(y+Y)/2
        reverse=phase=='stay'
        sign=-1 if reverse else 1
        face=z if reverse else Z1
        seat={'stay':870.5,'post':871.5,'tie':885}[phase]
        for label,a,b,r,obs in [('axial insertion',seat,face+sign*128,4.7 if phase=='post' else 4.5,scene),('125 mm bit',face,face+sign*125,3.5,scene),('30 mm handle',face+sign*125,face+sign*220,15,scene),('late bit',face,face+sign*125,3.5,set(I))]:
            tool=axis(x,y,a,b,r)
            hit=[(j,h) for j in sorted(obs-{k})if(h:=vol(tool,I[j]))>1e-5]
            records.append((phase,k,label,len(obs)-1,len(hit),ref[k,label],sum(h for j,h in hit),'|'.join(j for j,h in hit)))
report('access','phase id gauge targets hits L21_hits volume_mm3 obstacles',records)
print('Access rows, mismatches and obstructed',len(records),sum(t[4]!=t[5] for t in records),Counter((t[0],t[2])for t in records if t[4]))
# Expand selected tabletop head envelope to the stated maximum. Separate shank gauges.
square=D['square']; obs=[]
for dx,angle in [(0,0),(.15,.1),(.25,.1),(.35,.10),(.35,.25),(.55,0)]:
    b=square.rotate((0,0,0),(0,0,1),angle).translate((dx,0,0))
    for name in sorted(k for k in D if k.startswith('plate_M6')):
        x,y,z,X,Y,Z1=box(D[name]);x,y=(x+X)/2,(y+Y)/2
        c,s=math.cos(math.radians(angle)),math.sin(math.radians(angle))
        delta=math.hypot(x*(c-1)-y*s+dx,x*s+y*(c-1))
        q=axis(x,y,974,980,5.11)
        h=vol(q,b)
        obs.append((dx,angle,name,delta,.39-delta,vol(D[name],b),h))
report('dock','dx_mm angle_deg position axis_error_mm head_limit_remaining_mm nominal_hit_mm3 limit_hit_mm3',obs)
print('Tabletop nominal hit counts',Counter((r[0],r[1])for r in obs if r[-2]>1e-5))
print('Tabletop limit hits',Counter((r[0],r[1])for r in obs if r[-1]>1e-5))
# Test full Ø8.96 head axial insertion envelopes at sub-mm offsets on the six ties.
tests=[]
for k in sorted(j for j in bridge if 'M5' in j):
    x,y,z,X,Y,Z1=box(I[k]);x,y=(x+X)/2,(y+Y)/2
    d=math.hypot(x,y)
    for shift in (0,.10,.20,.25,.26,.40,.46):
        a=x*(1+shift/d);b=y*(1+shift/d)
        q=axis(a,b,885,890,4.48);s=axis(a,b,877.7,885,2.5)
        tests.append([k,shift,86-d-5.2,vol(q,I['base']),vol(s,I['base']),.4,I['stator_seat'].distance(q)])
report('ties','id radial_error_mm recess_ligament_mm head_contact_mm3 shank_contact_mm3 nominal_height_allowance_mm head_to_stator_min_mm',tests)
print('Worst outer tie ligament',min(t[2] for t in tests),'Minimum tie-to-seated stator at nominal',min(t[-1]for t in tests if t[1]==0))
print('First shank hits',min(t[1]for t in tests if t[4]>1e-5))
print('3D checks of translated rigid gauges only. No tolerance, fit, insertion, release or safety approval.')
