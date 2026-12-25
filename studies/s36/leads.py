"""Routing feasibility only. One independent path per insulated conductor."""
from readback import *
from math import radians,acos,sin,cos,pi
def route(y,tube):
    seq=[]
    def p(x,z):return cq.Vector(x,y,z)
    def line(a,b):seq.append(cq.Edge.makeLine(p(*a),p(*b)))
    def arc(x,z,r,a,b):
        u=lambda t:p(x+r*cos(t),z+r*sin(t))
        seq.append(cq.Edge.makeThreePointArc(u(a),u((a+b)/2),u(b)))
    # Initial 22 mm straight pigtail, then R32 down. R34 reverse bends and R26 into the underpan.
    # Top of the hood at the front. Underpan gauge ends before electronics.
    line((189,355),(211,355))
    arc(211,323,32,pi/2,0)
    a=acos(1-(243-199.3)/68)
    arc(209,323,34,0,-a)
    c=323-68*sin(a)
    arc(233.3,c,34,pi-a,pi)
    line((199.3,c),(199.3,236))
    arc(173.3,236,26,0,-pi/2)
    line((173.3,210),(103,210))
    path=cq.Wire.assembleEdges(seq)
    return cq.Workplane('YZ',origin=(189,y,355)).circle(tube).sweep(path).val(),path.Length()
log=[]
real=[]
for y in (-15,-5,5,15):
    for r in (3.,4.,5.):
        q,l=route(y,r)
        assert q.isValid()
        p=np.array(dim(q))
        ind=np.where(np.max(np.maximum(bounds[:,:3]-p[3:],p[:3]-bounds[:,3:]),axis=1)<-1e-5)[0]
        issues=[]
        near={}
        for n in ind:
            k=names[n]
            if k in ('N40_keepout','N40'):continue
            other=body[k]
            v=sum(abs(a.Volume())for a in q.intersect(other).Solids())
            if v>1e-5:issues.append(k)
            near[k]=q.distance(other)
        suffix=f'{y:+d}'
        log.append(dict(lane=suffix,radius_mm=r,length_mm=round(l,3),min_bend_mm=26,nearest=min(near,key=near.get),distance=round(min(near.values()),4),obstructions='|'.join(issues),qualified=0))
        print(log[-1],flush=True)
        if r==3:real.append(q)
save('pigtail',log)
f=io.BytesIO()
cq.Compound.makeCompound(real).exportBrep(f)
with zipfile.ZipFile(D/'leads.zip','w')as z:
    z.writestr(zipfile.ZipInfo('leads.brep',(2026,1,1,0,0,0)),f.getvalue(),compress_type=8)
