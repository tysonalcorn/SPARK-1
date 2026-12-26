"""Original numerical fit witnesses. Run from studies/g41."""
import sys,math,hashlib,contextlib,io
from pathlib import Path
base=Path(sys.argv[1]).resolve()
for f,sha in [('core.py','600bb7a5bc7e57c0a7b8c5a0bf1ac3ce7ca5f6908c95b0868200c808be630bf1'),
    ('results/Fixture39.zip','d209aa0540fd6ffa52e4fbb190ea6e7e078b9083a08b755c0f418f4128bf8deb'),
    ('results/parts.csv','34dcdeb3bf10a65bd1359d0b990de535a200d823066ef150dc71c9ea29e55a40')]:
    assert hashlib.sha256((base/f).read_bytes()).hexdigest()==sha
sys.path.insert(0,str(base))
from core import *
def nominal():
    a=readin(base/'results/parts.csv',base/'results/Fixture39.zip')
    assert len(a)==331
    return a
def B(x,X,y,Y,z,Z):return box(x,y,z,X,Y,Z)
C=cyl
def one(q):
    a=q.clean()
    assert len(a.Solids())==1 and a.isValid()
    return a.Solids()[0]
def move(q,x=0,y=0,z=0):return {k:s.translate((x,y,z))for k,s in q.items()}
def only(q,*pre):return {k:s for k,s in q.items()if k.startswith(pre)}
def omit(q,*labels):return {k:s for k,s in q.items()if not any(k in h for h in labels)}
class Log:
    def __init__(self):self.out=[]
    def check(self,name,trial,env):
        with contextlib.redirect_stdout(io.StringIO()):
            for k,q in trial.items():test(self.out,name,k,q,omit(env,(k,)))
    def finish(self,file):
        save(file,self.out)
        bad=[q for q in self.out if q['hits']]
        print(file,len(self.out),len(bad),[(q['stage'],q['id'],q['objects'][:62])for q in bad[:3]],flush=True)
def cad(name,p):
    rows=[dict(index=i,id=k,volume=round(q.Volume(),6),bounds=txt(bb(q)),release=0)for i,(k,q)in enumerate(p.items(),1)]
    assert all(len(q.Solids())==1 and q.isValid()for q in p.values())
    save(name,rows)
    writezip(p,name)
    print(name,len(rows),flush=True)
