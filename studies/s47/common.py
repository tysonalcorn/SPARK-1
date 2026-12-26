"""Original SPARK-1 S47 digital fit study."""
from pathlib import Path
import cadquery as cq, csv,zipfile,os,io,hashlib,math
cq.Shape._bool_op.__defaults__=(False,)
out=Path('results')
out.mkdir(exist_ok=True)
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def wr(name,fields,rows):
    with open(out/(name+'.csv'),'w',newline='')as f:
        w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
def frozen(filename,digest):
    p=Path(os.environ.get('SOURCE','../../work'))/filename
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,p
    return zipfile.ZipFile(p)
def load(blob):
    a=zipfile.ZipFile(io.BytesIO(blob))
    return dict(zip(a.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(a.read('assembly.brep'))).Solids(),strict=True))
def save(path,D):
    buf=io.BytesIO();cq.Compound.makeCompound(list(D.values())).exportBrep(buf)
    with zipfile.ZipFile(path,'w',8,compresslevel=6) as a:
        a.writestr('order.txt','\n'.join(D)+'\n');a.writestr('assembly.brep',buf.getvalue())
def bbox(s):
    b=s.BoundingBox();return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def near(a,b,pad=-1e-6):return all(a[i]<b[i+3]+pad and b[i]<a[i+3]+pad for i in range(3))
def common(s,t):return sum(abs(q.Volume())for q in s.intersect(t).Solids())
def verify(D,N,tag):
    B={k:bbox(v)for k,v in D.items()};rows=[];bad=[]
    for k in N:
        a=D[k];assert a.isValid() and len(a.Solids())==1,(k,a.isValid(),len(a.Solids()))
        for j,t in D.items():
            if k==j or (j in N and j<k) or not near(B[k],B[j]):continue
            vol=common(a,t);rows.append([k,j,round(vol,7)])
            if vol>.001:bad.append(rows[-1])
    wr(tag,'changed other mm3',rows);print(tag,len(rows),'overlaps',len(bad),bad[:16],flush=True)
    return bad
def norm(k):return k.split('-',1)[1] if k.split('-',1)[0].isdigit() else k
