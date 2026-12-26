# SPDX-License-Identifier: MIT
"""Contact-independent XY bounds from real S47 and G47 solids. Skip only virtual gauges."""
from core import *
import numpy as np
from scipy.spatial import ConvexHull
def study(what,v):
    # Sweep supports from tessellated geometry. Skip shapes whose whole box lies behind current support polygon.
    a=[];raw=[];depth=[]
    dirs=np.arange(720)*np.pi/360;V=np.stack([np.sin(dirs),np.cos(dirs)]).T
    high=np.full(len(V),-1e6)
    q=[]
    for k,t in v.items():
        if k in ('S25_dummy','D24_exclusion'):continue
        x,y,z,X,Y,Z=dims(t)
        q.append((k,t,x,y,z,X,Y,Z))
    for k,t,x,y,z,X,Y,Z in sorted(q,key=lambda k:-(k[5]-k[2])*(k[6]-k[3])):
        corners=np.array([[x,y],[x,Y],[X,y],[X,Y]])
        if np.all((V@corners.T).max(axis=1)<=high-0.3):continue
        verts,idx=t.tessellate(.1,.16)
        xy=np.array([p.toTuple()[:2]for p in verts])
        try:xy=xy[ConvexHull(xy).vertices]
        except Exception:xy=corners
        high=np.maximum(high,(V@xy.T).max(axis=1))
        a.extend(xy.tolist());raw.extend([k]*len(xy))
    h=np.array(a);ids=ConvexHull(h).vertices
    save(what+'_hull',[dict(id=raw[i],x=h[i,0],y=h[i,1])for i in ids])
    print(what,len(q),h.min(axis=0),h.max(axis=0))
def small():
    b=(home/'input'/'S47-narrow.zip').read_bytes();assert sha256(b).hexdigest()=='98eaa3168f8279a20d068a747f8696c7256e8a1817c3ca65cd68586d25fd1476'
    z=zipfile.ZipFile(io.BytesIO(b));v=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
    assert len(v)==2113
    study('S47',v)
if __name__=='__main__':
    small()
    study('G47',prior('vehicle'))
