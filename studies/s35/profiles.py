"""Find constant-section head parts without presuming process, threads or material."""
import csv, io, zipfile, hashlib, sys
from pathlib import Path
import cadquery as cq
from math import pi
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(sys.argv[1])
cq.Shape._bool_op.__defaults__=(False,)
def read(name):
    return list(csv.DictReader((ROOT/name).open()))
def write(name, rows):
    with (OUT/name).open('w') as h:
        w=csv.DictWriter(h,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
archive=ROOT/'cad/assembly.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc'
with zipfile.ZipFile(archive) as z:
    solids=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
bom={b['line_id']:b for b in read('BOM.csv')}
audit=[]
details=[]
for r,s in zip(read('validation/bom-occurrences.csv'),solids,strict=True):
    k=r['line_id']
    b=bom[k]
    if b['system']!='Head' or b['make_buy']!='Fabricate':continue
    bb=s.BoundingBox()
    dims=(bb.xlen,bb.ylen,bb.zlen)
    rec=dict(line=k,id=r['cad_id'],part=b['item'],size_mm=' '.join('%.4f'%i for i in dims),
        path='keep unresolved',axis='',thickness_mm='',edges='',inner_loops='',difference_mm3='',release=0)
    for j in sorted(range(3),key=lambda j:dims[j]):
        v=dims[j]
        cand=[f for f in s.Faces() if f.geomType()=='PLANE' and f.normalAt().toTuple()[j]<-.9999999
            and abs(f.Center().toTuple()[j]-(bb.xmin,bb.ymin,bb.zmin)[j])<1.e-5 and abs(v*f.Area()-s.Volume())<1.e-4]
        if len(cand)!=1:continue
        face=cand[0]
        q=cq.Solid.extrudeLinear(face.outerWire(),face.innerWires(),tuple(v if i==j else 0 for i in range(3)))
        if not q.isValid():continue
        err=abs(q.cut(s).Volume())+abs(s.cut(q).Volume())
        if err>1.e-5:continue
        circ=all(e.geomType()=='CIRCLE' and abs(e.Length()-2*pi*e.radius())<1.e-5 for e in face.Edges())
        method='inspect section'
        if circ and len(face.Edges())==2:method='ring geometry'
        if circ and len(face.Edges())==1:method='pin geometry'
        if not circ and v<=3 and min(dims)==v:method='thin profile'
        rec.update(path=method,axis='XYZ'[j],thickness_mm=round(v,6),edges=len(face.Edges()),
                   inner_loops=len(face.innerWires()),difference_mm3=round(err,8))
        if k in {'S30-B088','S30-B092'}:
            assert j==2 and abs(v-2)<.0001
            for i,e in enumerate(face.Edges()):
                start=e.startPoint().toTuple()
                end=e.endPoint().toTuple()
                center=e.arcCenter().toTuple() if e.geomType()=='CIRCLE' else [None,None]
                details.append(dict(line=k,edge=i+1,kind=e.geomType(),x0=round(start[0],6),y0=round(start[1],6),
                    x1=round(end[0],6),y1=round(end[1],6),cx=center[0],cy=center[1],
                    radius_mm=e.radius() if e.geomType()=='CIRCLE' else '',length_mm=round(e.Length(),6),release=0))
        break
    audit.append(rec)
write('head-profiles.csv',audit)
write('head-edges.csv',details)
from collections import Counter
print(Counter(r['path'] for r in audit),len(details))
print([(k,sum(q['line']==k for q in details)) for k in ('S30-B088','S30-B092')])
