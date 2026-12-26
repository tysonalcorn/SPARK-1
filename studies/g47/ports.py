# SPDX-License-Identifier: MIT
"""Raised boot and removable cradles are interface gauges. Harness attachment still open."""
from transfer import *
def build():
    v=read_gauge('lower')|read_gauge('draw_lugs')|read_gauge('guide')
    for r in data('replace'):v.pop(r['old'])
    add={};delta=[];hits=[];counts=[]
    for p,s in [('D',1),('U',-1)]:
        for name,m in [('SB50',.12),('XT60',.05)]:
            key=p+'0'+name
            b=v.pop(key)
            a=b.translate((0,0,21))
            add[key]=a
            for sign,obj in [(-1,b),(1,a)]:
                c=obj.Center();delta.append(dict(id=key,kg=sign*m,x=c.x,y=c.y,z=c.z))
        work={k:t for k,t in v.items() if k not in (p+'fore_cover',p+'aft_cover')and not k.startswith(p+'lid_M4')}
        for tag,gauge in [('pull',cub(145,237,280,480,237,299)),('insulated',cub(142,240,277,483,234,302))]:
            x=flip(gauge,s)
            n=compare(p+tag,{tag:x},work,hits)
            counts.append(dict(step=p+tag,bounds=ext(x),checked=len(work),hit=len(n)))
    compare('new',add,v,hits,True)
    for p,s in [('D',1),('U',-1)]:
        a,b=jig()
        rest={k:flip(t,s)for k,t in v.items()if not payload(k,p)and not k.startswith((p+'0lock',p+'gateM5',p+'lid_M4',p+'beam_screw',p+'face_bar'))and k not in (p+'fore_cover',p+'aft_cover')}
        keep={k:flip(t,s)for k,t in add.items()if k.startswith(p)}
        for dy in [0,10,50,85,100,150,177,205,240]:
            x={k:t.translate((0,dy,0))for k,t in keep.items()}
            moving={k:t.translate((0,dy,0))for k,t in b.items()}
            n=compare(p+str(dy),x,rest|a|moving,hits)
            counts.append(dict(step=p+str(dy),bounds=ext(cq.Compound.makeCompound(list(x.values()))),checked=len(rest|a|moving)*2,hit=len(n)))
    assembly('ports',add)
    save('port_delta',delta);save('port_stages',counts)
    if not hits:hits.append(dict(label='AABB separated all pairs',key='none',other='none',mm3=0,hit=0))
    save('port_contact',hits)
    full=read_gauge('review')|add
    export('vehicle',full)
if __name__=='__main__':build()
