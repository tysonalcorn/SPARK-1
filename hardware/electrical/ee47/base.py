import cadquery as cq, csv, zipfile, io, math, hashlib,sys
from pathlib import Path
cq.Shape._bool_op.__defaults__=(False,)
P=Path(__file__).resolve().parent;I=P/'inputs';O=P/'tables';O.mkdir(exist_ok=True)
def write(k,v):
 with (O/(k+'.csv')).open('w',newline='')as f:
    w=csv.DictWriter(f,list(v[0])+['release'],lineterminator='\n')
    w.writeheader()
    for r in v:w.writerow({j:round(t,8)if type(t)==float else t for j,t in r.items()}|{'release':0})
def read(path):return list(csv.DictReader(path.open()))
def bb(v):
 a=v.BoundingBox();return [a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax]
def raw(t):return ' '.join(f'{q:.5f}'for q in t)
def near(a,b):return min(min(a[i+3],b[i+3])-max(a[i],b[i])for i in range(3))>1e-5
def box(a):return cq.Solid.makeBox(*(a[i+3]-a[i] for i in range(3)),a[:3])
def scene():
 with zipfile.ZipFile(sys.argv[1])as z:
    assert hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()=='4b0eca0f973f200567695fdd747481e982a161e74d56ec6ebc055a08f89a380b'
    k=z.read('order.txt').decode().splitlines()
    a=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    assert len(k)==len(set(k))==len(a)
    return dict(zip(k,a))
if __name__=='__main__':
 d=scene()
 write('baseline',[dict(key=k,mm3=q.Volume(),bounds=raw(bb(q)))for k,q in d.items()])
 print('S46',len(d))
