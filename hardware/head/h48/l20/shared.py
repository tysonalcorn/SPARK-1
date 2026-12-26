from core import *
import numpy as np
with zipfile.ZipFile('G41-trial.zip')as z:
    assert sha(Path('G41-trial.zip').read_bytes())=='d8fee88115031dc967bc014780424be96281e2d09162e7da9d04eea3da3e76c0'
    keys=z.read('order.txt').decode().splitlines()
    D=dict(zip(keys,cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
assert len(keys)==len(D)==1137
F,G,U,L=[{k:D[k]for k in keys[i:j]}for i,j in [(0,443),(443,507),(507,1097),(1097,1137)]]
T={r['id']for r in csv.DictReader(open('peers/Cradle.csv'))}
assert len(T)==96
def ring(ri,ro,z,Z):return cz(0,0,z,Z,ro).cut(cz(0,0,z-1,Z+1,ri))
def bore(q,x,y,z,Z,r):return q.cut(cz(x,y,z,Z,r))
def station(r,n=8,phase=0):
    for i in range(n):
        a=math.radians(360*i/n+phase);yield r*math.cos(a),r*math.sin(a)
def drill(q,r,z,Z,R,n=8,phase=0):
    for x,y in station(r,n,phase):q=bore(q,x,y,z,Z,R)
    return q
def brief(q):return ' '.join('%.2f'%v for v in bb(q))
