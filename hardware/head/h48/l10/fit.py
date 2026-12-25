"""B-rep fit, staged access, enlarged sensors and cable corridor screens in mm."""
from mount import *


def volume(q,h):
    return sum(abs(s.Volume())for s in q.intersect(h).Solids())


def stages():
    old,new=read()
    parts=old|new
    n=list(parts)
    bounds={r['id']:np.fromstring(r['bounds_mm'],sep=' ')for r in rows(L9.parent/'l8/review/positions.csv')+rows(L9/'cad/register.csv')}
    b=np.array([bounds[k]if k in bounds else bb(parts[k])for k in parts])
    def near(g,pad=.001):
        z=bb(g)
        return [n[j] for j in np.flatnonzero((np.minimum(b[:,3:],z[3:])-np.maximum(b[:,:3],z[:3])).min(axis=1)>=-pad)]
    pairs=[]
    for k,q in new.items():
        for h in near(q):
            if h in new and h<=k:continue
            v=volume(q,parts[h])
            pairs.append(dict(part=k,other=h,common=round(v,7)))
            if v>.00001: print('INTERSECT',k,h,v,flush=True)
    emit(D/'check/pairs.csv',pairs)
    print('Pairs',len(pairs),flush=True)
    cases=[]
    def test(name,g,skip=(),only=None):
        hits={}
        for k in near(g):
            if k in skip or (only is not None and k not in only):continue
            v=volume(g,parts[k])
            if v>1e-5:hits[k]=round(v,5)
        cases.append(dict(case=name,hits='|'.join(sorted(hits)),overlap=round(sum(hits.values()),5),count=len(hits)))
        if hits:print(name,hits,flush=True)
    for k,(x,y,z)in CEN.items():
        test(k+' body plus',box(x-27.9,x+27.9,-27.9,27.9,z,z+41.5),[f'Laser{k}']+[i for i in new if i.startswith('C'+k)])
        for a in [-21.5,21.5]:
            for u in [-21.5,21.5]:
                test(f'{k}{a}_{u} driver',cz(3,z-105,z-7.51,x+a,u))
        s=1 if k=='F' else -1
        bottom=z+9
        end=627 if s>0 else 622
        x0=abs(x)-27.8
        rail=165 if s>0 else 163
        path=[(s*(x0-.1),0,bottom)]
        for a in range(0,91,5):
            path.append((s*(rail+16-16*sin(radians(a))),0,bottom+16*(1-cos(radians(a)))))
        for a in range(0,91,5):
            path.append((s*(rail-16*(1-cos(radians(a)))),0,end-16+16*sin(radians(a))))
        path.append((s*115,0,end))
        trace=[]
        for a,b2 in zip(path,path[1:]):
            v=np.subtract(b2,a)
            trace.append(cq.Solid.makeCylinder(3.2,np.linalg.norm(v)+.05,tuple(a),tuple(v)))
        test(k+' pigtail R16',cq.Compound.makeCompound(trace))
    test('depth plus',view(box(0,26.5,-62.25,62.25,-14.75,14.75)),['Depth','D4-47.5','D447.5'])
    for u in (6.14,14.26):
        test('USB pull '+str(u),view(box(u-7,u+7,-50.01,-24.01,-64.5,-14.51)))
        for y in (-44.51,-29.51):
            test(f'USB access {u} {y}',view(cz(2.4,-120,-14.51,u,y)))
        # 6 mm cable challenge. Round sweep by cylinders between 5-degree stations.
        path=[(u,-37.01,-46.)]+[(u-30*(1-cos(radians(a))),-37.01,-63.5-30*sin(radians(a)))for a in range(0,91,5)]+[(u-52,-37.01,-93.5)]
        tube=[]
        for a,b2 in zip(path,path[1:]):
            v=np.subtract(b2,a)
            tube.append(cq.Solid.makeCylinder(3.2,np.linalg.norm(v)+.4,tuple(a-.2*v/np.linalg.norm(v)),tuple(v)))
        test('USB R30 '+str(u),view(cq.Compound.makeCompound(tube)))
    for y in [-47.5,47.5]:
        test('D4 closed '+str(y),view(cx(4,-120,-11.1,0,y)))
        test('D4 loose '+str(y),view(cx(4,-120,-11.1,0,y)),only=set(new)-{'Bridge',*[i for i in new if i.startswith(('F1','F-','Fit_','N'))]})
    for y in [-70,70]:
        test('cap tool '+str(y),view(cx(3.25,35.05,280,0,y)))
    test('cap withdrawal',view(box(28.5,210,-76,76,-18,18)),['Cover','Cap-70','Cap70'])
    for y in [-63,63]:
        for z in [659,683]:
            test(f'front socket {y} {z}',cx(4,176.01,370,z,y))
            test(f'bridge before {y} {z}',cx(3,0,90.99,z,y),only=set(new))
    for y in [-125,125]:
        for z in [658,684]:
            test(f'root closed {y} {z}',cx(4.5,107.1,320,z,y))
            test(f'root pre-skin {y} {z}',cx(4.5,107.1,320,z,y),[k for k in new if k.startswith('Fit_')])
    for z in [660,678]:
        for y in [-30,30]:
            test(f'rear socket {y} {z}',cx(4,-363,-176.61,z,y))
    for y in [-94,94]:
        test('mic '+str(y),cx(3,148,475,810,y),only=set(new))
    test('EE33 UD33',box(-32.5,32.5,-84.5,4.5,763,807.5),only=set(new))
    test('EE33 terminal',box(-32.5,32.5,.5,49.5,761,811),only=set(new))
    test('S32 low bay',box(-115,637,-60,102,223,403),only=set(new))
    # Carriers with sensors already installed. Sweep by axial extrusion of clearance boxes.
    for case,g in [('forward exchange',box(166,512,-78,78,495,739)),('aft exchange',box(-480,-166.6,-42,42,499,687))]:
        test(case,g,skip=[k for k in new if k.endswith('out') or not k.startswith(('Fit_','N','F-','F1','Bridge'))])
    emit(D/'check/access.csv',cases)
    print('cases',len(cases),flush=True)


if __name__=='__main__':stages()
