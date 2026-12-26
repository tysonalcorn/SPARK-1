# SPDX-License-Identifier: MIT
"""Front power guard with removable uprights. Detached electrical volumes are envelope only."""
from foundation import *
def form(x,X,y,z,Z,r,w):
    t=cq.Workplane(obj=cub(x,X,-y,y,z,Z)).edges('|X').fillet(r)
    return t.faces('>X').edges().fillet(w).val()
def nose():
    v=read_gauge('A')
    f=v['service_plinth']
    q=f.fuse(cub(247,282,-92,92,240,244)).clean()
    g={};tools={};steps=[];ms=[]
    c=form(199,287,108,223,410,27,8).cut(form(198,284.4,105.4,225.6,407.4,24.4,5.4)).clean()
    # True rounded recess lines and side-by-side 5 mm slots. Enclosure still needs an internal electrical barrier.
    for i in range(5):
        for sign in [-1,1]:
            a=cq.Workplane(obj=cub(281,291,9,64,286+11*i,291+11*i)).edges('|X').fillet(2).val()
            c=c.cut(flip(a,sign))
    for y in (-85,85):
        r=cub(263,282,y-6,y+6,244,385)
        for x in (267,278):
            q=q.cut(zc(x,y,239,2.25,6));r=r.cut(zc(x,y,244,2,13))
            g['toe'+str(y)+'_'+str(x)]=zc(x,y,240,2,14).fuse(zc(x,y,236,3.5,4)).cut(cq.Workplane('XY',origin=(x,y,235)).polygon(6,3/cos(math.pi/6)).extrude(3.5).val())
            tools['toe'+str(y)+'_'+str(x)]=zc(x,y,150,3,86)
        for z in (266,368):
            key='front'+str(y)+'_'+str(z)
            c=c.fuse(xc(282,y,z,5,3)).cut(xc(281,y,z,2.4,9))
            r=r.cut(xc(269,y,z,2,14))
            g[key]=bolt(0,0,0,2,14,2.2,3.8,2.5).rotate((0,0,0),(0,0,1),-90).translate((287,y,z))
            tools[key]=xc(289.2,y,z,3.1,118)
        g['mast'+str(y)]=r
    g['service_plinth']=q
    g['shield']=c.clean()
    assembly('guard',g)
    for label,b in list(g.items())+[('previous',f)]:
        factor=1.27 if label=='shield' else 7.85 if label.startswith(('toe','front')) else 2.70
        cp=b.Center()
        ms.append(dict(id=label,kg=(-1 if label=='previous'else 1)*b.Volume()*factor*1e-6,x=cp.x,y=cp.y,z=cp.z))
    save('guard_delta',ms)
    print('delta',sum(m['kg']for m in ms))
    keys=[]
    for r in data('integrated'):
        if r['id']!='service_plinth' and bb(list(map(float,r['bounds'].split())),[-71,-114,145,518,114,415]):keys.append(r['id'])
    lower=read_gauge('lower')
    assert set(keys)<=set(lower)
    here={k:lower[k] for k in keys}
    compare('add',g,here,steps,True)
    compare('tool rear with shell rejected',{k:t for k,t in tools.items() if k.startswith('toe')},g,steps)
    compare('tool before shell and installation',{k:t for k,t in tools.items() if k.startswith('toe')},{k:t for k,t in g.items() if k!='shield'},steps)
    compare('tool front',{k:t for k,t in tools.items() if k.startswith('front')},g|here,steps)
    for a in [1,8,50,125,200]:
        compare('slide'+str(a),{'shield':c.translate((a,0,0))},here|{k:s for k,s in g.items()if k!='shield' and not k.startswith('front')},steps)
    save('guard_test',steps)
if __name__=='__main__':nose()
