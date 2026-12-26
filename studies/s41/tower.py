"""S41 review envelopes. No rated support. Run from studies/s41."""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'s39'))
from core import *
R=Path('../s39/results')
def old():
    assert h(R/'Fixture39.zip')=='d209aa0540fd6ffa52e4fbb190ea6e7e078b9083a08b755c0f418f4128bf8deb'
    return readin(R/'parts.csv',R/'Fixture39.zip')
def prism(x,y,z,height,d):
    return cq.Workplane('XY',origin=(x,y,z)).polygon(6,d/math.cos(math.pi/6)).extrude(height).val()
def rotfloor(q):return q.rotate((0,0,0),(0,1,1),180)
def envelope():
    # across X, along rail Y, Z out of rail. Feet have instrumented assumed taper.
    leg=box(-9,0,0,9,18,3).cut(box(-2.65,7,-1,2.65,14,4))
    for sec in [[(.65,0),(3.75,0),(1.80,-2),(.65,-1.0)],[(14.75,0),(18,0),(16,-2),(14.75,-.9)]]:
        leg=leg.fuse(yz(-2.375,2.375,sec))
    cheek=[(0,0),(18,0),(18,3),(3,18),(0,18)]
    A=leg.fuse(rotfloor(leg),yz(-9,-7,cheek),yz(7,9,cheek)).clean()
    return A.Solids()[0]
def setpair(distance):
    # Button represented at its maximum cylinder and 3 AF entry witness
    M=cyl(0,distance,-5,3,5).fuse(cyl(0,distance,3,5.63,9.32)).cut(prism(0,distance,4.43,1.5,3))
    N=box(-4.5,distance-4.5,-4.5,4.5,distance+4.5,-1.5).cut(cyl(0,distance,-5,0,5))
    return M.Solids()[0],N.Solids()[0]
def place(tag):
    path,z,i,j=tag.split('_')
    z,i,j=int(z),int(i),int(j)
    sense=1 if z in (198,218) or (z==415 and path=='beam') else -1
    if path=='rib':v=(0,-j,0);x,y=62*i,115*j
    elif path=='beam':v=(-i,0,0);x,y=52*i,125*j
    else:v=(i,0,0);x,y=72*i,125*j
    w=(0,0,sense)
    return cq.Plane((x,y,z+10*sense),xDir=tuple(np.cross(v,w)),normal=w).location
def assembly(p,axis=10.65):
    result=p.copy()
    M,N=setpair(axis)
    local={'gusset':envelope(),'rail_M5':M,'rail_nut':N,'wall_M5':rotfloor(M),'wall_nut':rotfloor(N)}
    locs={}
    for k in p:
        if not k.endswith('_gusset'):continue
        name=k[:-7]
        t=locs[name]=place(name)
        for suffix,v in local.items():
            assert name+'_'+suffix in p
            result[name+'_'+suffix]=v.moved(t)
    assert len(locs)==28
    return result,locs
def seat(q):
    tests=[]
    for i,(k,v)in enumerate(q.items()):test(tests,'seated',k,v,dict(list(q.items())[:i]))
    return tests
def write(name,p,kind):
    for k,v in p.items():assert len(v.Solids())==1 and v.isValid(),k
    rows=[dict(id=k,group=kind[k],bounds=txt(bb(q)),mm3=round(q.Volume(),5),cx=round(q.Center().x,5),cy=round(q.Center().y,5),cz=round(q.Center().z,5),release=0)for k,q in p.items()]
    save(name,rows)
    writezip(p,name)
    out=readin(D/(name+'.csv'),D/(name+'.zip'))
    print('readback',name,len(out),flush=True)
def fixed(p):
    # Local table patch, no foundation credit.
    host=box(-200,-200,162.6,200,200,175.3)
    for i,j in product([-1,1],repeat=2):
        x,y=130*i,130*j
        host=host.cut(cyl(x,y,161,177,10.5))
        k=f'T_{i}_{j}_'
        p[k+'bolt']=cyl(x,y,140,190,10).fuse(prism(x,y,190,6.4,17)).Solids()[0]
        p[k+'nut']=prism(x,y,149.1,11.5,17).cut(cyl(x,y,148,161,10)).Solids()[0]
        for side,z in [('top',188),('bottom',160.6)]:
            p[k+side]=cyl(x,y,z,z+2,20).cut(cyl(x,y,z-1,z+3,10.5)).Solids()[0]
    p['T_interface']=host.Solids()[0]
    return p
def trials(p,locs,groups):
    t=[]
    frame={k:v for k,v in p.items()if groups[k]in ('bracket','base','frame','table')}
    for k,loc in locs.items():
        for side in ('rail','wall'):
            tag=k+'_'+side+'_M5'
            for label,L,d,a in [('short',33,4.8,5.64),('long',95,4.8,5.64),('holder',30,12,27.64),('head feed',12,9.32,5.64)]:
                v=cyl(0,10.65,a,a+L,d)
                if side=='wall':v=rotfloor(v)
                test(t,label,tag,v.moved(loc),{key:other for key,other in frame.items()if key!=tag})
    for i,j in product([-1,1],repeat=2):
        x,y=130*i,130*j
        for label,z,Z in [('short upper',190,350),('tall upper',190,450),('below',50,162.6)]:
            omit=f'T_{i}_{j}_'
            test(t,label,omit,cyl(x,y,z,Z,28),{k:v for k,v in p.items() if not k.startswith(omit)})
    return t
if __name__=='__main__':
    oldp=old()
    p,locs=assembly(oldp)
    q=fixed(p.copy())
    groups={r['id']:r['group']for r in read(R/'parts.csv')}
    groups.update({k:'table'for k in q if k not in p})
    write('tower',q,groups)
    checks=seat(q)
    save('tower-seat',checks)
    print('pairs',sum(r['candidates'] for r in checks),sum(r['narrow']for r in checks),sum(r['hits']for r in checks),flush=True)
    tools=trials(q,locs,groups)
    save('tools',tools)
    for k in sorted(set(r['stage']for r in tools)):print(k,sum(t['hits']>0 for t in tools if t['stage']==k))

