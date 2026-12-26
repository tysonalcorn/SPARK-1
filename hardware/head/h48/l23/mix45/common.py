"""Original SPARK-1 S45 digital fit study."""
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
def S():return frozen('S44.zip','5b68234932cc2e390193e97f962005e94a8d71c871726e8f0b0200230c398dc6')
def G():return frozen('G44.zip','c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a')
r='studies/s44/results/'
def norm(k):return k.split('-',1)[1] if k.split('-',1)[0].isdigit() else k
def base():
    d=load(S().read(r+'joint.zip'));assert len(d)==1964
    g=G()
    def module(name):
        p='studies/g44/results/'+name
        return dict(zip([i['id']for i in read(g.read(p+'.csv'))],cq.Shape.importBrep(io.BytesIO(g.read(p+'.brep'))).Solids(),strict=True))
    N=module('elbow')
    rm={k:v for k,v in d.items() if norm(k)in N or norm(k).startswith(('G28_E_','G23_palm','H27_finger'))}
    for k in rm: del d[k]
    for k,q in module('view_park').items():
        if k in ('cuff','cuff_line','cuff_trim','body','hi','lo'):N['G44_'+k]=q
    for k,v in module('cheek').items():
        N['G44_'+k]=v.rotate((0,0,0),(0,-1,0),-76).translate((154.6416122,0,697.4757413))
    N['G44_USB_grip']=module('dock_0')['T']
    print('baseline retired',len(rm),'added',len(N),'parked',len(d)+len(N),flush=True)
    return d|N,N,rm
if __name__=='__main__':
    D,N,R=base()
    verify(D,N,'arm-pairs')
    save('../../work/arm.zip',D)
    wr('action','id disposition mm3',[[k,l,round(s.Volume(),5)]for l,parts in [('replace',R),('include',N)]for k,s in parts.items()])
