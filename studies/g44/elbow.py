# SPDX-License-Identifier: MIT
"""Mating-face comparison using the original G28 shoulder gauge. No OEM model."""
from core import *
def make(v):
    def local(k,a):return move(v[k],E,0,-a)
    def world(t,a):return move(t,0,E,a)
    repl={k.replace('_S_','_E_'):move(q,S,E,0).translate((0,-6,0))for k,q in v.items() if k.startswith('G28_S_')}
    assert len(repl)==29
    u=local('G28_U_channel',65).cut(box(-100,-365,-70,136,96,140))
    u=u.fuse(cy(0,-327.5,0,33,10.5),box(20,-324,-20,20,2,40)).clean()
    u=u.cut(cy(0,-328,0,11,12))
    f=local('G28_F_yoke',10).cut(box(-110,-345,-70,162,155,140))
    # Internal ring over the actuator case. Axial plate and web are outside the reserved case.
    flange=cy(0,-311.5,0,45.5,5).cut(cy(0,-312,0,31.2,7))
    case=cy(0,-306.5,0,45.5,85.7).cut(cy(0,-307,0,42.5,88))
    # Open both sides of the cowl while retaining opposed front and back stiffening paths.
    case=case.cut(box(-35,-301,-60,70,72,120))
    rib=box(41,-311.5,-17,5.2,90.7,34)
    land=box(42,-232.8,-17,13,12,34).cut(box(48,-233,-14,8,10.2,28))
    f=f.fuse(land,rib,flange,case).clean()
    for k,t in repl.items():
        if 'out' in k:
            c=(axis(t)-E)/ph(65)
            u=u.cut(cyl(c,-334,1.7,20))
        if 'case' in k:
            c=(axis(t)-E)/ph(10)
            f=f.cut(cyl(c,-314,1.7,12))
    repl['G28_U_channel']=world(u.clean(),65)
    repl['G28_F_yoke']=world(f.clean(),10)
    # Open local inside edge of the cosmetic cover. Preserve original fastener bosses.
    shell=local('V25_dist_shell',65).cut(cy(0,-333,0,34,9))
    repl['V25_dist_shell']=world(shell,65)
    for k,t in repl.items():assert len(t.Solids())==1 and t.isValid(),k
    return repl
def matrix(v,upd):
    prior={'G28_U_channel','G28_F_yoke','V25_dist_shell'}|{k for k in v if k.startswith('G28_E_')}
    rest={k:q for k,q in v.items()if k not in prior}
    bounds={k:dims(q)for k,q in (rest|upd).items()}
    changes=[]
    for k,t in upd.items():
        for m,w in rest.items():
            if not bb(bounds[k],bounds[m]):continue
            d=intersect(t,w)
            changes.append(dict(a=k,b=m,overlap=d,hit=int(d>1e-4)))
        rest[k]=t
    return changes
def access(upd):
    rows=[]
    for k,s in upd.items():
        if not k.startswith(('G28_E_out','G28_E_case')):continue
        layer='case'if 'case' in k else 'out'
        x=axis(s);y=dims(s)[1]
        path=cyl(x,y-80,3,80)
        for stage in ['early','closed']:
            hit=[]
            for m,w in upd.items():
                if m==k:continue
                if stage=='early'and (m.startswith('V25') or (layer=='case' and ('_out' in m or 'U_channel'in m))):continue
                if bb(dims(path),dims(w))and intersect(path,w)>1e-5:hit.append(m)
            rows.append(dict(station=k,stage=stage,hits=len(hit),blocker=' '.join(hit)))
    return rows
if __name__=='__main__':
    v=vehicle();print('loaded',flush=True)
    q=make(v)
    print('built',flush=True)
    for k,s in q.items():
        if k in ('G28_U_channel','G28_F_yoke','V25_dist_shell'):print(k,s.Volume(),v[k].Volume(),flush=True)
    assembly('elbow',q)
    r=matrix(v,q);save('near_elbow',r)
    for s in r:
        if s['hit']:print(s)
    a=access(q);save('elbow_access',a)
    print('access',[(r['station'],r['blocker'])for r in a if r['stage']=='early'and r['hits']])

