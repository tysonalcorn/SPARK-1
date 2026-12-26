"""Tool sweep against frozen tower. No head or powered equipment."""
import cadquery as c
from pathlib import Path
import csv,io,zipfile,sys,hashlib,math
c.Shape._bool_op.__defaults__=(False,)
s,g,e,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
def read(p,h):
    data=p.read_bytes();assert hashlib.sha256(data).hexdigest()==h
    return zipfile.ZipFile(io.BytesIO(data))
def get(z,prefix):
    names=[r['id']for r in csv.DictReader(io.StringIO(z.read(prefix+'.csv').decode()))]
    v=zipfile.ZipFile(io.BytesIO(z.read(prefix+'.zip'))).read('assembly.brep')
    return dict(zip(names,c.Shape.importBrep(io.BytesIO(v)).Solids(),strict=True))
tower=get(read(s,'39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91'),'studies/s41/results/tower')
stage=get(read(g,'945a8d8f1d6f1f5208367fa0bce4766e393c8aa8fc7ced64d73f604b588e0078'),'studies/g41/results/Cradle')
q=read(e,'3e407c2a73d9e660bb6a7550ecae8698f26fd1b0e7f50395e1c0fa231f312c1c')
r='hardware/electrical/ee41/peer/'
k=[i['id']for i in csv.DictReader(io.StringIO(q.read(r+'states.csv').decode()))if i['state']=='inert']
import tempfile
with tempfile.NamedTemporaryFile(suffix='.step')as fp:
    fp.write(q.read(r+'inert.step'));fp.flush()
    dummy=dict(zip(k,c.importers.importStep(fp.name).val().Solids(),strict=True))
assert set(stage)&set(tower)=={'T_interface'}
d=tower|stage|dummy
assert len(d)==457
bb={n:a.BoundingBox()for n,a in d.items()}
def box(x,y,z,X,Y,Z):return c.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def cyl(x,y,z,r,L):return c.Solid.makeCylinder(r,L,(x,y,z),(0,1,0))
rows=[];tools=[]
def test(z,name,w,ignore=''):
    hits=[];gap=5.;pair='';p=w.BoundingBox()
    for n,b in bb.items():
        if n==ignore:continue
        if p.xmin>b.xmax+5 or p.xmax<b.xmin-5 or p.ymin>b.ymax+5 or p.ymax<b.ymin-5 or p.zmin>b.zmax+5 or p.zmax<b.zmin-5:continue
        a=d[n];dist=w.distance(a)
        if dist<gap:gap=dist;pair=n
        if dist<.00001 and sum(abs(j.Volume())for j in a.intersect(w).Solids())>.00001:hits.append(n)
    rows.append([z,name,len(hits),' '.join(hits),round(gap,6),pair,ignore,0])
for z in (338,368):
    seat='seat'+str(z)
    test(z,'through_axis',cyl(62,-310,z,5,420),seat)
    # Long leg along X, 60 degree adjustment. 2 mm radial envelope around centerline.
    # Conservative block includes hex corners and elbow. Stop at the face of the uncut screw.
    test(z,'rear_of_key',box(60,78,z-2,310,102,z+2))
    test(z,'socket_tip',box(60,90,z-2,64,110,z+2),seat)
    test(z,'turn_60',box(60,87,z-31,121,94,z+31))
    test(z,'finger_28',box(96,76,z-43,310,104,z+43))
    test(z,'glove_40',box(96,70,z-49,310,110,z+49))
    tool=cyl(62,90,z,1.45,20).fuse(c.Solid.makeCylinder(1.45,57,(62,90,z),(1,0,0))).clean()
    tools.append(tool)
    for deg in range(-30,31,5):test(z,'index_'+str(deg),tool.rotate((62,90,z),(62,91,z),deg),seat)
with (out/'tool.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('z envelope hits ids mm_capped5 nearest excluded release'.split());w.writerows(rows)
print('exceptions',[v[:4]for v in rows if v[2]])
c.exporters.export(c.Compound.makeCompound(tools),str(out/'keys.step'))
