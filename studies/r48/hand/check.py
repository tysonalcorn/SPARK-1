"""Independent G44 local STEP checks. Run from review root, CadQuery 2.7."""
import zipfile,io,csv,hashlib,tempfile
from pathlib import Path
import cadquery as cq
pins={
  "results/elbow.csv": "794fb79aeed97af50f2a9d1091bcb2cb8f540cef2e95318f0e189846bae3ad3c",
  "results/elbow.step": "a97947a66dcb263ec527a39389b067e8356288a3c56ca9fb49b3ba21d176661a",
  "results/dock_12.csv": "9461d6a11dcac937572c67e192bd50f541d2cd2c194710fc131cd82c33c17860",
  "results/dock_12.step": "ee502875da02410a2236e5eca61382b0f8d04bb1f9efb005517d88f961278084",
  "results/revised_tray0.csv": "72529315d83547d4409aa017b09402aa68ef024ec88db16f32bd1d9aae647647",
  "results/revised_tray0.step": "402fbcad80376a9eb7085b972c2b8874eae500e5276e624a2e60f07b1dafc3d0",
  "results/elbow_access.csv": "44be090100767a67c8a8f4795b3ad471892df6dd29d04f50789ae30a2be6116c"
}
raw=Path('inputs/SPARK-1-G44-review.zip').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a'
z=zipfile.ZipFile(io.BytesIO(raw))
files={}
for n,h in pins.items():
    key,=[k for k in z.namelist() if ('/'+k).endswith('/studies/g44/'+n)]
    files[n]=z.read(key)
    assert hashlib.sha256(files[n]).hexdigest()==h
def rows(k):return list(csv.DictReader(io.StringIO(files['results/'+k+'.csv'].decode())))
def model(k):
    with tempfile.TemporaryDirectory() as root:
        p=Path(root)/'part.step'
        p.write_bytes(files['results/'+k+'.step'])
        solids=cq.importers.importStep(str(p)).solids().vals()
    q={}
    for s,r in zip(solids,rows(k),strict=True):
        assert abs(s.Volume()-float(r['mm3']))<.01 and s.isValid(),r['id']
        q[r['id']]=s
    print(k,len(q),'STEP volumes and validity checked',flush=True)
    return q
def vol(s,t):return sum(x.Volume() for x in s.intersect(t).Solids())
def dim(s):
    b=s.BoundingBox()
    return [(getattr(b,k+'min'),getattr(b,k+'max')) for k in 'xyz']
def near(s,t):return all(a<=d and b>=c for (a,b),(c,d) in zip(dim(s),dim(t)))
d=model('dock_12')
h,t,dummy,sleeve=[d[k] for k in ('host','T','S25_dummy','S25_sleeve')]
def pair(s):return sum(vol(s,d[w]) for w in ['hi','lo'])
print('USB host gaps dummy,sleeve,palm',*[round(h.distance(s),4) for s in (dummy,sleeve,d['body'])])
for dz in [0,.19,.21]:
    print('vertical error',dz,'dummy overlap mm3',round(vol(h,dummy.translate((0,0,dz))),5))
for angle in [-.1,0,.1]:
    print('pitch about tip shoulder deg',angle,'sleeve overlap mm3',round(vol(h,sleeve.rotate((464,-263,780),(464,-262,780),angle)),6))
for dz in [0,.99,1.01]:
    print('T vertical shift',dz,'jaw overlap mm3',round(pair(t.translate((0,0,dz))),6))
for dy in [0,1,5,15,25,30]:
    print('T transverse shift',dy,'jaw overlap mm3',round(pair(t.translate((0,dy,0))),6))
r=model('revised_tray0')
o=r['ordinary']
print('Tray palm clearance',round(o.distance(r['body']),4))
for j in ('hi','lo'):
    for a,b in [(503,532.99),(533.01,541)]:
        sub=o.intersect(cq.Solid.makeBox(50,50,b-a,(240,-288,a)))
        print(j,'jaw gap to cylinder in z band',a,b,round(sub.distance(r[j].intersect(cq.Solid.makeBox(50,50,b-a,(240,-288,a)))),6))
q=model('elbow')
series={}
for row in rows('elbow_access'):
    k,stage=row['station'],row['stage']
    (x0,x1),(y,y1),(z0,z1)=dim(q[k])
    targets={n:b for n,b in q.items() if n!=k and (stage=='closed' or not(n.startswith('V25') or 'case' in k and ('_out' in n or 'U_channel' in n)))}
    for name,radius,length in [('tool',3,80),('withdrawal',2.75,33),('tool+1mm',3.5,80)]:
        tool=cq.Solid.makeCylinder(radius,length,((x0+x1)/2,y,(z0+z1)/2),(0,-1,0))
        hits=[n for n,b in targets.items() if near(tool,b) and vol(tool,b)>1e-5]
        if name=='tool':assert sorted(hits)==sorted(row['blocker'].split()),(k,hits)
        series.setdefault((stage,name),[]).append(bool(hits))
for key,v in series.items(): print(*key,'blocked',sum(v),'of',len(v))

