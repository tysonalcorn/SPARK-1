"""Four solid-ended uprights, a crossmember and six bottom joints. Millimetres. Review only."""
import math, cadquery as cq
import numpy as np
cq.Shape._bool_op.__defaults__=(False,)
def bb(q):
    b=q.BoundingBox()
    return np.array([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def gap(a,b):return max(max(a[:3]-b[3:]),max(b[:3]-a[3:]))
def box(x,y,z,l,w,h):return cq.Solid.makeBox(l,w,h,(x-l/2,y-w/2,z))
def zc(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,(x,y,z))
def yc(x,y,z,r,l):return cq.Solid.makeCylinder(r,l,(x,y-l/2,z),(0,1,0))
def one(q):
    a,=q.Solids()
    assert a.Volume()>0 and a.isValid()
    return a
def vol(a,b):return sum(abs(t.Volume())for t in a.intersect(b).Solids())
def fmt(v):return ' '.join('%.7f'%x for x in v)
def axes():
    return {s+str(j)+str(u):(62*a+d,125*b)for s,b in [('L',1),('R',-1)]for j,a in enumerate([-1,1])for u,d in enumerate([0]if b>0 else [-10,10])}
posts={'L0':'post-L0','L1':'T29_post_L','R0':'post-R0','R1':'T29_post_R'}
def ring():
    def rounded(x,y,z,l,w,h,r):
        return cq.Workplane('XY',origin=(x,y,z)).box(l,w,h,centered=(True,True,False)).edges('|Z').fillet(r).val()
    a=rounded(0,0,192,220,270,16,14).cut(rounded(0,0,191,84,190,20,10))
    for i in (-1,1):
        a=a.cut(rounded(110*i,0,191,60,188,20,9))
        for b in (-1,1):
            x,y=i*94,b*114
            a=a.cut(zc(x,y,191,8.1,8),cq.Solid.makeCone(8.8,8.1,.7,(x,y,192)),zc(x,y,195,5.2,16))
    for x,y in axes().values():
        a=a.cut(zc(x,y,190,4.6,20),zc(x,y,201.45,7.2,8),cq.Solid.makeCone(7.2,7.8,.6,(x,y,207.4)))
    return one(a.clean())
def slot(x,y,angle):
    # Open end at top. Circular stop at Z233.5 leaves the lower end solid.
    z=233.5
    p=[(2.63,1),(2.63,-1.5),(5,-1.5),(5,-4.7),(3.36,-6.34)]
    q=cq.Workplane('XY',origin=(0,0,z)).polyline(p+[(-u,v) for u,v in reversed(p)]).close().extrude(635).val()
    end=yc(0,-.25,z,2.63,2.5).fuse(yc(0,-3.1,z,5,3.2),cq.Solid.makeCone(5,3.36,1.64,(0,-4.7,z),(0,-1,0)))
    return q.fuse(end).clean().rotate((0,0,0),(0,0,1),angle).translate((x,y,0))
def upright(k):
    w,x,y=(20,62,125)if k[0]=='L'else(40,62,-125)
    if k[1]=='0':x=-x
    q=cq.Workplane('XY',origin=(x,y,208)).rect(w,20).extrude(657).edges('|Z').fillet(1.5).val()
    cutters=[slot(x+w/2,y,-90),slot(x-w/2,y,90)]
    for t,(c,b)in axes().items():
        if t[:2]!=k:continue
        q=q.fuse(zc(c,b,202,7,7))
        cutters.extend([slot(c,b+10,0),slot(c,b-10,180),
                        zc(c,b,847,2.5,20),zc(c,b,201,4.6,26.6),yc(c,b,219.5,7.54,22)])
    q=q.cut(*cutters).clean()
    for z in ([315,610]if y>0 else [315,610,787,805]):q=q.cut(yc(x,y,z,3.05,22))
    if x>0:
        q=q.cut(yc(x,y,415,2.56,22))
        for z in [538,560]:q=q.cut(cq.Solid.makeCylinder(2.8,w+2,(x-w/2-1,y,z),(1,0,0)))
    # The old inaccessible 2040 internal core becomes interrupted through-windows.
    if y<0:
        for lo,hi in [(280,302),(327,397),(433,522),(572,598),(625,767),(816,840)]:
            q=q.cut(cq.Workplane('XZ',origin=(x,y+11,(lo+hi)/2)).slot2D(hi-lo,6,90).extrude(22).val())
    return one(q.clean())
def station(x,y):
    barrel=yc(x,y,219.5,7.5,19.6).cut(zc(x,y,210,4,18))
    b=1 if y>0 else -1
    barrel=barrel.cut(box(x,y+b*9.7,219.5,1.5,1.2,16))
    washer=zc(x,y,190.4,8,1.6).cut(zc(x,y,190,4.3,3),cq.Solid.makeCone(4.8,4.3,.5,(x,y,190.4)))
    bolt=zc(x,y,182.4,6.635,8).fuse(zc(x,y,190.4,4,35))
    bolt=bolt.cut(cq.Workplane('XY',origin=(x,y,182.2)).polygon(6,6/math.cos(math.pi/6)).extrude(4.2).val())
    return {'barrel':one(barrel),'washer':one(washer),'M8':one(bolt)}

def rebuild():
    from export import model
    rows, shapes = model()
    old = {r['id']: q for r,q in zip(rows,shapes,strict=True)}
    change = {'C30_crossmember': ring()}
    for k in posts:
        change['C30_post_'+k] = upright(k)
    for k,(x,y) in axes().items():
        for tag,q in station(x,y).items():
            change['C30_'+tag+'_'+k] = q
    assert len(change)==23
    for k,q in change.items():
        assert np.max(np.abs(bb(old[k])-bb(q)))<.001, k
        assert abs(q.Volume()-old[k].Volume())<.02, k
    # Shortened rib receiver interfaces are retained as editable solids.
    for j in range(2):
        key='C30_receiver_'+str(j)
        change[key]=old[key]
    return cq.Compound.makeCompound([change[r['id']] for r in rows if r['id'] in change])

if __name__ == '__main__':
    import sys
    if len(sys.argv)!=2:raise SystemExit('Usage: python tools/frame.py OUTPUT.step')
    s=rebuild()
    assert len(s.Solids())==25
    s.exportStep(sys.argv[1])
    print('Rebuilt frame study', len(s.Solids()))
