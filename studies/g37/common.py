"""G37 original study interfaces. CadQuery 2.7, mm, assertions required."""
from pathlib import Path
import sys
g,s,l,f,out=map(Path,sys.argv[1:6])
sys.path.insert(0,str(g.resolve()))
from core35 import *
from views35 import write_views
def read(p):
    return list(csv.DictReader(p.read_text().splitlines()))
def pin(p,d):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==d,p
pin(s/'structure.zip','1ac43bfe2bd08e87431f34834d21769578fbfb92db18fcf1664ae1b81c92dac3')
pin(s/'views.csv','c9ecfd582334b06d8512e3be5602c37c2037da009a45150dcc1faa09b21b9fd1')
pin(s/'seated.csv','9e07907101fa1c6f04fefea43148a951efae73971bed85a77c460a8886e0f01e')
pin(s/'sensor-state.csv','a02a61705d3e9e66e060ee64829bb34952267a16bd97d71c9d63d472dcd7e1e4')
pin(s/'anchor-ids.csv','08d45a90d4e572519de24ded41fb4464795b8961bd5679634835db96702b79b1')
# Ignore STEP end-of-line whitespace only. Both reviewed exports normalize identically.
standard=b'\n'.join(r.rstrip() for r in (s/'anchors.step').read_bytes().splitlines())+b'\n'
assert hashlib.sha256(standard).hexdigest()=='630f5e398dd99fb292ccbdc02321a02e6c222a77d253eedd4feea69ca99dda7f'
pin(g/'results/carrier.csv','f100ce0e529bed0bdca0f07292bde6c6ece99f4a8230ff6241ba5f0bfc406b3b')
pin(l/'L10.zip','b353632a16d2678fda42d8750c3e96665c97f42b19309b169754a85fb5ab9e8d')
pin(f/'mounts.zip','7351a80409cd6729b384fd636b7e82b68186b0f3d4d78bd9e79e53b29b7cc6a9')
pin(f/'register.csv','4b8ee2dae8a87d8053a044bf97d2f66001bc6e60060459e789dcac18ec2a08e0')
pin(g/'results/cassette.zip','82694fde8993149f7defb7ff278d94758b27e00ad4fade7dbed8ae5bccdba7ed')
def view(p,name,ids=None):
    with zipfile.ZipFile(p)as z:
        solids=cq.Shape.importBrep(io.BytesIO(z.read(name+'.brep'))).Solids()
        if ids is None:ids=z.read(name+'.txt').decode().splitlines()
        return dict(zip(ids,solids,strict=True))
def layer(name):
    return view(s/'structure.zip',name,[r['id'] for r in read(s/'views.csv')if r['view']==name])
def stock():
    # Build from retained project layers. Verify every bound before any use.
    p=load()
    old=view(g/'results/cassette.zip','seated',[r['id']for r in read(g/'results/cassette.csv')if r['view']=='seated'])
    entry=layer('entry')
    pool=p|old|entry|view(l/'L10.zip','parts')|view(f/'mounts.zip','parts')
    numeric=read(s/'sensor-state.csv')
    body={r['id']:pool[r['id']] for r in numeric}
    assert len(body)==2161
    for r in numeric:
        k=r['id']
        a=np.fromstring(r['bounds'],sep=' ')
        assert max(abs(extent(body[k])-a))<.001,k
    return body
def anchors():
    ps=cq.importers.importStep(str(s/'anchors.step')).val().Solids()
    alpha=read(s/'anchor-ids.csv')
    for q,r in zip(ps,alpha,strict=True):
        assert q.isValid()and max(abs(extent(q)-np.fromstring(r['bounds'],sep=' ')))<.002,r
    return dict(zip([r['id'] for r in alpha],ps))
def B(x,X,y,Y,z,Z):
    return box((x,y,z),(X,Y,Z))
def cylinder(pt,axis,r,h):
    return cq.Solid.makeCylinder(r,h,pt,axis)
def tube(x,y,z,r,h):
    return cylinder((x,y,z),(0,0,1),r,h)
_bb={}
def screen(stage,parts,env,track,closest=False):
    for q in env.values():
        if q not in _bb:_bb[q]=extent(q)
    scene=Scene(env,{k:_bb[q] for k,q in env.items()},env.keys())
    for k,q in sorted(parts.items()):
        common=scene.hits(q,k)
        gap=10000.
        name=''
        if closest:
            bb=extent(q)
            t=np.linalg.norm(np.maximum(0,np.maximum(bb[:3]-scene.bb[:,3:],scene.bb[:,:3]-bb[3:])),axis=1)
            for j in np.argsort(t):
                if t[j]>gap:break
                other=scene.names[j]
                if other==k:continue
                gap,name=min((gap,name),(q.distance(env[other]),other))
        track.append(dict(stage=stage,id=k,against=len(env),hits=len(common),
                mm3=round(sum(common.values()),6),conflicts=' '.join(common),
                gap_mm=round(gap,6)if closest else '',nearest=name,release=0))
out.mkdir(parents=True,exist_ok=True)
