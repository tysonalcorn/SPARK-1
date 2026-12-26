# SPDX-License-Identifier: MIT
"""Restricted contact refinements, fastener clearance and force limits."""
from action import *

def bracket():
    return box(34,-286,-15,10,8.5,30)
def center(x,z,p,d=174,offset=0):
    a=joints(x,z,p,d,offset)
    if not a:return {},None
    b=palm(38)|{'adapter':bracket()}
    return {k:move(t,0,pivot(a)[2],p)for k,t in b.items()},a
def run():
    v=vehicle()
    p=updated(v)
    test=[]
    for k in ['cuff','cuff_trim','cuff_line']:
        for j,t in p.items():
            if k==j or not bb(dims(p[k]),dims(t)):continue
            overlap=intersect(p[k],t)
            test.append(dict(id=k,against=j,overlap=overlap))
            if overlap>.0001:print(test[-1])
    for k,q in v.items():
        if k.startswith(('H27_','S25_')):print(k,[round(t,2) for t in dims(q)])
    save('shell',test)
    rows=[]
    for label,a,gap in cases():
        if not a:continue
        t=move(bracket(),0,pivot(a)[2],a[2])
        candidates={}
        for k,q in v.items():
            i=groups.get(k,-1)
            if i==-1 and not bb(dims(q),dims(t)):continue
            w=transform(k,q,a)
            if bb(dims(w),dims(t)):
                overlap=intersect(t,w)
                if overlap>1e-5:candidates[k]=overlap
        rows.append(dict(pose=label,hits=len(candidates),mm3=sum(candidates.values()),members=' '.join(candidates)))
    save('adapter',rows)
    for r in rows:
        if r['hits']:print(r)
    t=read((out/'arm_mass.csv').read_bytes())
    host=box(464,-343,700,22,160,160).cut(box(460,-267.5,778.5,15,9,3))
    mock={k:v[k].translate((295,0,285)) for k in ['S25_sleeve','S25_dummy','S25_tail']}|{'host':host}
    poses=[]
    for angle in range(-90,1,5):
        b,a=center(445,780,angle)
        if not b:continue
        vol={k+'~'+j:intersect(s,g)for k,s in b.items() for j,g in mock.items() if bb(dims(s),dims(g))}
        bad={k:v for k,v in vol.items() if v>1e-5}
        for estimate in ['planning','adverse']:
            cable=1 if estimate=='planning' else 3
            motor=sum(float(r['mass_kg'])*complex(float(r['local_x']),float(r['local_z']))for r in t if r['elbow']=='80'and r['estimate']==estimate and r['link']=='2')
            grav=abs(((motor+.055*174)*ph(angle)).real)*.00980665
            for f in [10,20]:
                tor=1.5*(grav+cable*.174+f*.174*abs(ph(angle).imag))
                poses.append(dict(angle=angle,load=f,estimate=estimate,W=tor,blocked=int(bool(bad)),ratio=tor/5,mm3=sum(bad.values()),members=' '.join(bad)))
        if angle==-90:assembly('host',b|mock)
    save('usb_angle',poses)
    print('USB',[(p['angle'],p['members'],round(p['W'],2))for p in poses if p['load']==20 and p['estimate']=='planning'])
    adj=[]
    for angle in [0,5,10,15,20,25,30]:
        x=450+(735*ph(angle).imag-49)/ph(angle).real
        target=gauge('push'+str(angle))
        for offset in [0,13]:
            cx=x-offset*math.tan(radians(angle))
            a=joints(cx,1016,0,194,12)
            if a:
                b={k:move(t,0,pivot(a)[2],0)for k,t in palm(16).items()}
                vol=sum(intersect(t,h)for t in b.values()for h in target.values()if bb(dims(t),dims(h)))
                if angle==20 and offset:assembly('bar',b|target)
            adj.append(dict(angle=angle,edge_mm=offset,command=cx,reachable=int(a!=None),overlap=vol if a else ''))
    save('bar_offset',adj)
    print('bar',[(r['angle'],r['overlap']) for r in adj if r['edge_mm']])
    ref={k:w for k,w in v.items() if k.startswith(('S25_','H27_'))}
    adj=[]
    for hz,gap in product(range(495,516),[38,42]):
        b,a=center(150,hz,-90)
        b={k:move(t,0,pivot(a)[2],-90)for k,t in palm(gap).items()}
        bad={k+'~'+j:intersect(s,g)for k,s in b.items()for j,g in ref.items()if bb(dims(s),dims(g))}
        adj.append(dict(z=hz,opening=gap,overlap=sum(bad.values()),contact_height=max(0,min(502.5,hz+22)-max(487.5,hz-20)),members=' '.join(k for k,w in bad.items()if w>1e-5)))
    save('cradle',adj)
    print('dock',[(r['z'],r['members']) for r in adj if r['opening']==42])
if __name__=='__main__':run()
