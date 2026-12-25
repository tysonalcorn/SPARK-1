"""L12 static gauge check. Run with python -B audit.py, CadQuery 2.7.0."""
import csv, hashlib, io, math, zipfile
from pathlib import Path
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
import numpy as np

D = Path(__file__).resolve().parent
H = D.parents[1]
if not __debug__:
    raise RuntimeError("Keep assertions enabled")


def table(path, key):
    with (H / path).open() as stream:
        return {r[key]: r for r in csv.DictReader(stream)}


src = H / 'l8/native/C7B.zip'
assert hashlib.sha256(src.read_bytes()).hexdigest() == '54aa30e19a6a482e8130e9a4d947024d43d628b8a648c4d77877c128c44a7867'
with zipfile.ZipFile(src) as z:
    obj = dict(zip(z.read('installed.txt').decode().splitlines(),
                   cq.Shape.importBrep(io.BytesIO(z.read('installed.brep'))).Solids(), strict=True))
reg = table('l11/results/assembly.csv','id')
bom = table('l10/order-index.csv','line_id')
meta = table('l8/native/members.csv','id')
bounds = {k:np.fromstring(r['bounds'],sep=' ') for k,r in reg.items()}
assert len(obj) == 801


def retained(key):
    q = obj[key]
    b = q.BoundingBox()
    assert np.allclose([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax], bounds[key], rtol=0, atol=.0001),key
    return q


def cylinders(k, axis=None, point=None):
    out = []
    for f in retained(k).Faces():
        if f.geomType() != 'CYLINDER':
            continue
        c = BRepAdaptor_Surface(f.wrapped).Cylinder()
        a = np.array(c.Axis().Direction().Coord())
        p = np.array(c.Location().Coord())
        if axis is not None:
            if abs(a @ axis) < .999999 or np.linalg.norm(np.cross(p-point,axis)) > .0001:
                continue
            a = axis
        ends = [a @ v.toTuple() for v in f.Vertices()]
        out.append((round(2*c.Radius(),4), round(min(ends),4), round(max(ends),4), a, p))
    return sorted(out, key=lambda x:x[0], reverse=True)


def part(n,i):
    row = bom[f'S30-B{n:03}']
    assert int(row['quantity']) == 4
    return row['cad_ids'].split('|')[i]


def clearance(k, a, p, diameter):
    match = [x for x in cylinders(k,a,p) if x[0]==diameter]
    assert len(match)==1, (k, diameter)
    return match[0][1:3]


def space(k,x,y,lo,hi):
    # Distances to nearest neighboring bounding boxes across the body height.
    # For an upward socket approach replace hi by the working length.
    return min((math.hypot(max(u-x,x-U,0),max(v-y,y-V,0)),key)
               for key,(u,v,w,U,V,W) in bounds.items()
               if key not in (k,"H9_CP_bridge","H9_CP_bridge_post_"+k[-1]) and W>lo+.0001 and w<hi-.0001 and key.startswith('H9_CP_')
               and not key.startswith(('H9_CP_bridge_M25x6','H9_CP_Pi_base_M25x5')))


out = []
for n,s,seat,hole,thread in [(71,207,'H9_P13_FR4',2.3,2),(85,229,'H9_GV_sight_ring',2.3,2),
                             (87,211,'H9_CP_shelf',2.8,2.5),(89,230,'H9_CP_bridge',2.8,2.5),
                             (90,217,'H9_CP_shelf',3.4,3)]:
    for i in range(4):
        k = part(n,i)
        features = cylinders(k)
        od,l,h,a,p = features[0]
        bore = next(x for x in features[1:] if x[2]-x[1]>5)
        stud = sum(x[2]-x[1] for x in features[1:] if x[2]-x[1]<=5)
        lower,upper = clearance(seat,a,p,hole)
        u,v = clearance(part(s,i),a,p,thread)
        assert abs(min(abs(lower-h),abs(upper-l))) < .0001
        target = 'H9_GV_carrier' if n==85 else k
        start,end = clearance(target,a,p,thread) if n!=89 and n!=71 else bore[1:3]
        reach = min(v,end)-max(u,start)
        reserve = end-start-reach
        second = None
        margin = tool = shallow = ''
        if n==71:
            t,b = clearance('H9_opticV_post_insert_'+str(i),a,p,2)
            second = stud
            reserve = b-t-stud
        if n==87:
            f,g = clearance('H9_CP_Pi4B_2GB',a,p,2.7)
            top = cylinders(part(89,i),a,p)
            assert abs(g-top[0][1])<.0001 and abs(f-h)<.0001
            second = max(x[2]-x[1] for x in top if x[2]-x[1]<=5)-(g-f)
            reserve -= second
        if n in (87,89):
            r,neighbor = space(k,*p[:2],l,h)
            margin = round(r-5/math.sqrt(3),4)
            if n==89:
                tool = round(space(k,*p[:2],l,h+35)[0]-3.5,4)
                shallow = round(space(k,*p[:2],h-5,h+35)[0]-3.5,4)
        if n==90:
            f,g = clearance('L_crown_plate',a,p,3.4)
            second = clearance(part(214,i),a,p,3)[1]-g
            reserve -= second
            cones = [f.BoundingBox() for f in retained('L_crown_plate').Faces() if f.geomType()=='CONE']
            b, = [b for b in cones if math.hypot(b.center.x-p[0],b.center.y-p[1])<.001]
            assert abs(b.xlen-6.6)<.001 and abs(b.zlen-1.6)<.001
        assert abs(reach-{71:4.4,85:2,87:3,89:4,90:6}[n])<.0001
        out.append(dict(line=f'S30-B{n:03}',id=k,diameter=od,body=round(h-l,3),bore_gauge=bore[0],
                        stud=round(stud,3),seat=seat,seat_hole=hole,screw=part(s,i),
                        reach=round(reach,3),second_reach='' if second is None else round(second,3),
                        axial_reserve=round(reserve,3),AF5_radial_lower=margin,
                        OD7_prebridge_lower=tool,OD7_shallow_lower=shallow,CAD_g=round(float(meta[k]['gram']),4),release=0))
assert len(out)==20
cut = sum(r['body']+r['stud']+3 for r in out)
total = cut*1.25+50
assert total<914.4
print('20 parts plus one spare per family and 50 mm end loss',total,'mm')
with (D/'results.csv').open('w',newline='') as stream:
    writer = csv.DictWriter(stream, fieldnames=list(out[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
