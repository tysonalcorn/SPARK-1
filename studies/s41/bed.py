"""Horizontal rear ladder study, mutually exclusive with the upright table and head. X is up."""
from tower import *
def soft(tag,x,y,z):
    return prism(0,0,0,6,10).rotate((0,0,0),(0,1,0),90).translate((x,y,z))
def xr(x,X,y,z,d):
    return rod((x,y,z),(1,0,0),d,X-x)
def ring(x,y,z):
    return xr(x,x+1.6,y,z,12).cut(xr(x-1,x+2,y,z,6.4)).Solids()[0]
def frame():
    p=readin(D/'tower.csv',D/'tower.zip')
    # Only the rear X- plane subframe. No skids, heel angles, body or plate.
    group={r['id']:r['group']for r in read(D/'tower.csv')}
    return {k:v for k,v in p.items()if k.startswith(('post-1','rib_-1_')) or (group[k]=='bracket' and k.startswith('rib_') and k.split('_')[2]=='-1')}
def bed(f):
    q=f.copy();kinds={k:'ladder' for k in f};idmap={}
    for z,h1 in [(261,-74),(285,-72),(790,-72),(812,-74)]:
        b='P' if h1==-72 else 'S'
        # external host bores reserved, no table structure implied
        tag=f'{b}{z}_'
        d=22.225 if b=='P' else 25.4
        top=h1+d
        bar=box(h1-12.7,-190,z-9.525,h1,190,z+9.525)
        holes=[-170,170]
        for y in [-125,125]:
            k=tag+str(y)+'_'
            cap=box(top,y-30,z-9.525,top+6.35,y+30,z+9.525)
            for i in (-1,1):
                a=k+str(i)
                c=y+20*i
                holes.append(c)
                bore=xr(-90,-31,c,z,6.6)
                cap=cap.cut(bore)
                q['shoe_'+a]=box(h1,c-7.9375,z-9.525,top,c+7.9375,z+9.525).cut(bore).Solids()[0]
                origin=top+7.95
                q['bolt_'+a]=xr(origin-60,origin,c,z,6).fuse(prism(0,0,0,4,10).rotate((0,0,0),(0,1,0),90).translate((origin,c,z))).Solids()[0]
                q['nut_'+a]=soft(a,h1-20.3,c,z).cut(xr(h1-21,h1-14,c,z,6)).Solids()[0]
                q['under_'+a]=ring(h1-14.3,c,z)
                q['over_'+a]=ring(top+6.35,c,z)
                idmap[a]=(origin,c,z,h1)
            q['cap_'+k[:-1]]=cap.Solids()[0]
        for c in holes:bar=bar.cut(xr(-90,-31,c,z,8.5 if abs(c)==170 else 6.6))
        q['bed_'+tag[:-1]]=bar.Solids()[0]
    for m,z in [('A',196.475),('B',876.525)]:
        v=box(-81.05,-190,z-9.525,-42.95,190,z+9.525)
        for y in [-170,170]:v=v.cut(xr(-83,-40,y,z,8.5))
        q['end_'+m]=v.Solids()[0]
    kinds.update({k:k.split('_')[0]for k in q if k not in kinds})
    return q,kinds,idmap
def testbed(f,q,g,bolts):
    tests=[]
    fixture={k:v for k,v in q.items()if k not in f}
    for a,(o,c,z,h1) in bolts.items():
        pool={k:v for k,v in q.items() if k not in ('bolt_'+a,'nut_'+a,'under_'+a,'over_'+a)}
        test(tests,'upper access',a,xr(o,48,c,z,16),pool)
        test(tests,'lower access',a,xr(-173,h1-14.30,c,z,16),pool)
        test(tests,'shaft entry',a,xr(o-60,o+72,c,z,6),pool)
    no_caps={k:v for k,v in fixture.items()if g[k] in ('shoe','bed','end')}
    for k,v in f.items():
        # Swept axis-aligned boxes from 80 above. Post ends and adjacent edges remain conservative.
        x,y,z,X,Y,Z=bb(v)
        test(tests,'vertical lower before caps',k,box(x,y,z,X+80,Y,Z),no_caps)
    for k,w in fixture.items():
        if g[k] not in ('end','bed'):continue
        x,y,z,X,Y,Z=bb(w)
        for i in [-170,170]:test(tests,'host bore projection',k+str(i),xr(X,40,i,(z+Z)/2,20),q)
    save('bed-access',tests)
    contacts=[]
    backup={k:v for k,v in fixture.items()if '_P' not in k}
    for name,axis,lim in [('primary missing',(-1,0,0),2),('upward',(1,0,0),2.225),('side Y+',(0,1,0),2.0625),('side Y-',(0,-1,0),2.0625),('end Z+',(0,0,1),2),('end Z-',(0,0,-1),2)]:
        base=backup if name=='primary missing'else fixture
        for k,w in f.items():
            if not k.startswith('post'):continue
            for d1 in (-.05,.05):test(contacts,name,k+' '+str(lim+d1),w.translate(tuple(i*(lim+d1) for i in axis)),base)
    save('bed-limits',contacts)
    print('access',len(tests),sum(r['hits'] for r in tests),'limit probes',len(contacts),sum(r['hits']>0 for r in contacts))
def loads(f,q,g):
    calc=[]
    for role,data in [('ladder',f),('torso',{k:v for k,v in readin(D/'tower.csv',D/'tower.zip').items() if not k.startswith('T_') and k!='C39_ctrl'})]:
        mass={r['id']:float(r['density_g_cm3']) for r in read(R/'parts.csv')if r['id'] in data}
        kg={k:v.Volume()*mass[k]*1.e-6 for k,v in data.items()}
        cgs={k:v.Center().toTuple() for k,v in data.items()}
        m=sum(kg.values())
        cg=np.array([sum(v.Volume()*mass[k]*v.Center().toTuple()[i]*1e-6 for k,v in data.items())/m for i in range(3)])
        print(role,m,txt(cg))
        W=m*9.80665
        if role=='ladder':
            for a,b in [(285,790),(261,812),(261,790),(285,812)]:
                F=W*(b-cg[2])/(b-a)
                calc.append(dict(metric='rear ladder, assumed contacting lines',lower_z=a,upper_z=b,lower_N=round(F,5),upper_N=round(W-F,5),mass_kg=round(m,6),cg=txt(cg),release=0))
            falltable=[]
            for fall in (2,4):
                for stroke in (.1,.5,1,5):
                    falltable.append(dict(drop_mm=fall,stroke_mm=stroke,average_N=round(W*(1+fall/stroke),3),ideal_peak_N=round(2*W*(1+fall/stroke),3),release=0))
            save('fall',falltable)
            save('line-reactions',calc)
        if role=='torso':
            xx=[]
            for typ,x,y,z in [('plate',130,130,175.3),('post',62,125,208)]:
                for wt in [0,2]:
                    for n in range(4):
                        corners=list(product((-x,x),(-y,y)))
                        lost=corners.pop(n)
                        pts=np.array([[1,X,Y] for X,Y in corners]).T
                        inv=np.linalg.inv(pts)
                        tmp={k:v for k,v in data.items()if typ=='plate' or k not in ('bench_plate','skid-1','skid1') and not k.startswith('floor_M5')}
                        out=sum((np.array([1,*cgs[k][:2]])*kg[k]for k,v in tmp.items()),np.array([1,-19.5,5])*wt)
                        base=inv@(out*9.80665)
                        bound=base-np.linalg.norm(inv[:,1:],axis=1)*100*(865-z)
                        xx.append(dict(plane=typ,dummy_kg=wt,lost=txt(lost),mass_kg=round(out[0],6),tension_N=round(max(0,-min(bound)),3),controlling_xy=txt(corners[int(np.argmin(bound))]),release=0))
            save('external',xx)
    toolmass=sum(v.Volume()*(7.85 if g[k]in ('bolt','nut','over','under')else 2.7)*1e-6 for k,v in q.items()if k not in f)
    print('detached jig proxy kg',toolmass)
if __name__=='__main__':
    f=frame()
    q,g,bolts=bed(f)
    print(len(f),len(q),flush=True)
    write('bed',q,g)
    tests=seat(q)
    save('bed-seat',tests)
    print('bed contacts',sum(r['hits'] for r in tests),flush=True)
    testbed(f,q,g,bolts)
    loads(f,q,g)

