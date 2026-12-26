# SPDX-License-Identifier: MIT
"""Two transverse ties, paired one-piece cheek backbones, low-gap roller comparison."""
from core import *
def flip(t,s):return t if s>0 else t.mirror('XZ')
def hexY(x,y,z,af,h):
    return cq.Workplane('XZ',origin=(x,y+h,z)).polygon(6,af/cos(math.pi/6)).extrude(h).val()
def bolt(x,y,z,r,l,H,R,A):
    return cy(x,y-l,z,r,l).fuse(cy(x,y,z,R,H)).cut(hexY(x,y+H*.5,z,A,H))
def gx(k):
    return dict(zip([r['id']for r in sub(k)],cq.Shape.importBrep(io.BytesIO(package('G45').read('studies/g45/results/'+k+'.brep'))).Solids(),strict=True))
ties=[-124,108]
x0,z0=25.2,42
def plate(d):
    # Upper split pads and driving interfaces retained. Consolidate both and the new tie land.
    t=d['Laft_plate'].fuse(d['Lfore_plate'],cub(-157,128,115.2,125.2,14,66),cub(-7,58,115.2,125.2,52,75))
    t=t.cut(cy(x0,114,z0,13.15,13))
    for x,z in product(ties,[26,54]):
        t=t.cut(cy(x,114,z,4.4,14),cy(x,114,z,6.75,4.4))
    return t.clean()
def bearingparts():
    a=cy(x0,115.4,z0,13,9.8).fuse(cy(x0,125.2,z0,20,9),cy(x0,134.2,z0,15,70),cy(x0,204.2,z0,10,40))
    a=a.cut(cy(x0,115,z0,6,75),cy(x0,224.2,z0,4,21))
    plus={'stub':a,'inboard':bolt(x0,-115.2,z0,6,25,12,9,10).mirror('XZ'),
          'HTH':cy(x0,204.2,z0,40,40).cut(cy(x0,203,z0,10,44)),
          'keeper':cy(x0,244.2,z0,14,4).cut(cy(x0,244,z0,4.25,5)),
          'end':bolt(x0,248.2,z0,4,20,8,6.5,6)}
    return plus
def new(d):
    q={k:v for k,v in d.items()if not k.endswith('_plate')}
    for t,x in enumerate(ties):
        web=cub(x-9,x+9,-115.2,115.2,15,65)
        for s in [-1,1]:
            for z in [26,54]:
                boss=cy(x,115.2,z,6.5,3)
                web=web.fuse(flip(boss,s)).cut(flip(cy(x,90,z,4,31),s))
        q['transverse_'+str(t)]=web.clean()
    pad=plate(d)
    tools={}
    for s,a in [(1,'L'),(-1,'R')]:
        q[a+'wall']=flip(pad,s)
        for k,p in bearingparts().items():q[a+'backup_'+k]=flip(p,s)
        for t,x in enumerate(ties):
            for z in [26,54]:
                k=a+'tie_'+str(t)+'_'+str(z)
                q[k]=flip(bolt(x,125.2,z,4,30,8,6.5,6),s)
                tools[k]=flip(cy(x,133.2,z,3.55,138).fuse(cy(x,271.2,z,15,92)),s)
        tools[a+'end']=flip(cy(x0,256.2,z0,3.55,60).fuse(cy(x0,316.2,z0,15,92)),s)
        tools[a+'inboard']=flip(cy(x0,-30,z0,5.84,133.2),s)
    return q,tools
def mass(k,b):
    if k.endswith(('body','tread','head','plug')):return 'carry envelope',0
    if k.endswith('HTH'):return 'roller',.60
    if k.endswith(('rail','wall')) or k.startswith('transverse'):return 'aluminum',.0000027*b.Volume()
    return 'steel',.00000785*b.Volume()
def metrics():
    d=gx('pod')
    q,tools=new(d)
    for k,b in q.items():assert len(b.Solids())==1,k
    assembly('gear',q);assembly('drivers',tools,False)
    rows=[]
    for k,b in q.items():
        c=b.Center();mat,kg=mass(k,b)
        rows.append(dict(id=k,material=mat,kg=kg,x=c.x,y=c.y,z=c.z))
    save('metal',rows)
    print('weighed hardware comparison',sum(r['kg']for r in rows))
    reports=[]
    compare('internal',q,{},reports,True)
    original=gx('access')
    compare('installed tools',tools,q,reports)
    compare('station tools',original,{k:b for k,b in q.items()if not k.endswith('plug')},reports)
    bare={k:s for k,s in q.items()if not k.endswith(('tread','plug','body','head'))}
    compare('backbone first',tools,bare,reports)
    save('internal',reports)
if __name__=='__main__':metrics()
