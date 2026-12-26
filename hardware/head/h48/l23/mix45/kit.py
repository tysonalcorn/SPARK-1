# SPDX-License-Identifier: MIT
"""S45 split neck ledges on four body panels, centered seam and tray return."""
from common import *
def b(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def c(x,y,z,d,L,axis=(1,0,0)):return cq.Solid.makeCylinder(d/2,L,(x,y,z),axis)
def ring(pts,a0,a1):
    return cq.Workplane('XZ').polyline(pts).close().revolve(a1-a0,(0,0),(0,1)).val().rotate((0,0,0),(0,0,1),a0)
def dress(D):
    new={};deltas=[]
    def put(key,p,mat=1.27):
        prev=D[key];p=p.clean()
        assert p.isValid() and len(p.Solids())==1,(key,p.isValid(),len(p.Solids()))
        new[key]=p
        for label,q,s in [('old',prev,-1),('new',p,1)]:
            deltas.append([label+'-'+key,'ALL',round(s*q.Volume()*mat*1e-6,9),*[round(i,6)for i in q.Center().toTuple()],'S45 upper body change'])
    for side in [-1,1]:
        k='cowl_'+str(side)
        # Leave both sets of raised relief and all four positive seats. Add 0.9 each to centre gap.
        q=D[k].cut(b(130,-1.4,180,288,1.4,417))
        for z in [259,374]:q=q.cut(c(265,side*65,z,5.4,10))
        put(k,q)
    for i in [115,223]:
        for s in [-1,1]:
            # Major-diameter planning length. Tip extends 0.8 beyond the backing bar.
            k=f'bezel_arm_M3_{i}_{s}'
            ext=c(i,-218,s*21.4,3,2.8,(0,1,0)).rotate((0,0,0),(0,1,0),-10).translate((-145.72475,0,644.51305))
            put(k,D[k].fuse(ext),7.85)
    for num,front,side in [(994,True,1),(995,False,1),(1446,False,-1),(1447,True,-1)]:
        k=next(k for k in D if k.startswith(str(num)+'-'))
        # Independent of the existing safety collar. Four upper body flares re-use panel attachment points.
        a0,a1=(.45,33.5) if front else (146.5,179.55)
        if side<0:a0,a1=-a1,-a0
        lip=ring([(161.2,890.8),(174.4,890.8),(174.4,894),(173.6,897),(170.8,902),(167.3,907),(163.8,913),(163.1,916),(161.2,916),(161.8,912.2),(165.4,905.9),(169,900.8),(171.65,896.2),(172.1,893.1),(161.2,893.1)],a0,a1)
        web=ring([(132,889),(174.4,889),(174.4,891.1),(132,891.1)],a0,a1)
        web=web.intersect(b(149.4,-100,888,190,100,893) if front else b(-190,-100,888,-154.1,100,893))
        put(k,D[k].fuse(web).fuse(lip))
    # Wrap the fascia around the exposed outboard stringer end. No change to load path.
    wing=cq.Workplane('XZ',origin=(0,-327,0)).polyline([(254,449),(269,440),(303,427),(337,424),(344,426),(344,454),(254,454)]).close().extrude(3).edges('|Y').fillet(2).val()
    bend=b(340.5,-330,428,345,-318,452)
    wing=wing.fuse(bend)
    for i in [0,1,2]:
        x=276+i*11
        wing=wing.cut(cq.Workplane('XZ',origin=(0,-329,0)).polyline([(x,444),(x+4,444),(x+8,451),(x+4,451)]).close().extrude(3).val())
    put('trim_tray',D['trim_tray'].fuse(wing))
    wr('panel-delta','id scope kg x y z note',deltas)
    print('net',sum(i[2]for i in deltas),flush=True)
    return new
def addons(D):
    p=Path('loop/result')
    A=dict(zip((p/'order.txt').read_text().splitlines(),cq.Shape.importBrep(str(p/'assembly.brep')).Solids(),strict=True))
    W=load(Path('wheels/wheel.zip').read_bytes())
    for f in [p/'removed.txt',Path('wheels/retire.txt')]:
        for k in f.read_text().splitlines():
            if k.strip():del D[k]
    return A|W
if __name__=='__main__':
    D=load(Path('../../work/arm.zip').read_bytes())
    panel=dress(D)
    N=panel|addons(D)
    D.update(N)
    bad=verify(D,N,'body-pairs')
    if bad:raise ValueError('nominal assembly overlap')
    save(out/'joint.zip',D);save(out/'panel.zip',panel)
    print('solids',len(D))
