# SPDX-License-Identifier: MIT
"""G47 + EE48 independent offline checks. Python 3.11, CadQuery 2.7, SciPy."""
from pathlib import Path
from itertools import product
from math import sqrt,hypot,degrees,cos,sin,pi
from collections import Counter
import csv
import cadquery as cq
from scipy.optimize import linprog
P=Path(__file__).resolve().parents[1]
G=P/'G47/studies/g47/results'
E=P/'EE48/hardware/electrical/ee48/tables'
def read(n):
    with open(n,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
g=9.80665
def retention():
    records=read(G/'vehicle.csv')
    body=dict(zip([r['id'] for r in records],cq.Shape.importBrep(str(G/'vehicle.brep')).Solids(),strict=True))
    assert len(body)==2138
    for side,sgn in [('L',1),('R',-1)]:
        wall=body[side+'wall']
        group=[k for k in body if k.startswith(side+'backup_')]
        assert len(group)==5
        head=body[side+'backup_inboard']
        # Full 22.1 mm straight outward sweep overbounded by coaxial solid cylinders
        # at screw, pilot, shoulder, shaft, roller. Includes the central voids.
        sections=[(103.2,115.2,9),(115.2,125.2,13),(125.2,134.2,20),(134.2,204.2,15),(204.2,244.2,40),(244.2,256.2,14)]
        tested=set();hits=[]
        for y0,y1,r in sections:
            a=cq.Solid.makeCylinder(r,y1-y0+22.1,(25.2,sgn*y0,42),(0,sgn,0))
            for item in records:
                k=item['id']
                if k in group:continue
                x,y,z,u,v,w=map(float,item['bounds'].split())
                j,h=sorted([sgn*y,sgn*v])
                if u<=25.2-r or x>=25.2+r or w<=42-r or z>=42+r or h<=y0 or j>=y1+22.1: continue
                tested.add(k)
                volume=sum(abs(t.Volume()) for t in a.intersect(body[k]).Solids())
                if volume>1e-4:hits.append((k,y0,round(volume,3)))
        print(side,'head diameter / radial clearance to wall / tested solids / sweep hits',round(head.BoundingBox().xlen,3),round(head.distance(wall),3),len(tested),hits)
        assert abs(head.distance(wall)-4.15)<1e-4
if __name__=='__main__': retention()
def state(rows):
    m=sum(float(r['kg']) for r in rows)
    return (m,*(sum(float(r['kg'])*float(r[j]) for r in rows)/m for j in 'xyz'))
def brake(s,a):
    m,x,y,z=s[a['case']]
    bias=float(a['shift']); x+=bias; y-=bias
    mu,lat=float(a['mu']),float(a['lateral'])
    push=22.2 if a['case']=='pull_down0.0' else 0
    demand=m*g*(.02+.05*int(a['stop']))+push
    front=(x+202+(z*(demand-push)+1219*push)/(m*g))/378
    left=(y+236)/472
    # Variables ordered (back right X,Y; back left X,Y; front right X,Y; front left X,Y).
    constraints=[];lim=[];bounds=[];mom=[]
    for k,(f,l) in enumerate(product([0,1],repeat=2)):
        traction=mu*m*g*(front if f else 1-front)*(left if l else 1-left)
        bounds.extend([(0,0 if str(k) in a['lost'] else 23.6/.0675),(-lat*traction,lat*traction)])
        mom.extend([(-236+472*l-y)/1000,(-202+378*f-x)/1000])
        for j in range(12):
            ang=(j+.5)*pi/6
            constraints.append([0]*2*k+[cos(ang),sin(ang)]+[0]*(6-2*k))
            lim.append(traction*cos(pi/12))
    # Force balance imposed as equality, rather than maximizing opposing force.
    out=linprog([0]*8,constraints,lim,[[1,0]*4,[0,1]*4,mom],[demand,0,(-263-y)*push/1000],bounds=bounds,method='highs')
    assert out.status in (0,2)
    return out.success
def report(tag,s):
    m,x,y,z=s['park']
    print(tag,'park kg and mm',*[round(a,6) for a in (m,x,y,z)])
    print('front-right loss miss mm nominal, adverse +24x -24y',*[round(((x+13+d)*236+(-y+d)*189)/hypot(236,189),4) for d in (0,24)])
    L=(x+202)/378; W=(236-y)/472
    for h,drag in [(.003,.07),(.00635,.055)]:
        arm=sqrt(h*(.135-h));factor=1.5*m*g
        print('lip mm / max share / elastic and concentrated torque Nm',h*1000,*[round(q,5) for q in ((23.6/factor-drag*.0675)/arm, factor*(L*W*arm+drag*.0675),factor*(min(L,W)*arm+drag*.0675))])
    stop=.06/(.35*g*W*(1+((236+y)/180)**2))
    print('right rail zero ms, yaw deg/s, forward tip g',round(1000*stop,4),round(degrees(.35*g*W*(236+y)/1000/.18**2*stop),4),round((176-x)/z,5))
    a=read(G/'authority.csv')
    counts=Counter();diff=Counter()
    for q in a:
        ok=brake(s,q)
        if int(ok)!=int(q['possible']):diff[(q['case'],q['lost'],int(ok))]+=1
        if q['lost'] in ('02','13'):counts[float(q['lateral'])]+=int(ok)
    print('exact static equilibrium successes by lateral cap (32 each), changed labels vs G47 (case,lost,new)',dict(counts),dict(diff))
    work=[]
    for q in read(G/'backup.csv'):
        m,x,y,z=s[q['pose']]
        sx,sy,gap,stroke,d=map(float,[q[k] for k in ('lost_x','lost_y','gap','crush','delta')])
        n=hypot(236,189)
        lever=((x+13+sx*d)*sx*236+(y+sy*d)*sy*189)/n
        roller=(38.2*sx*236+224.2*189)/n
        height=gap+stroke
        drop=0 if lever<=0 else z+(height*lever-z*roller)/hypot(roller,height)
        joules=m*g*drop/1000
        if tag=='G47':assert abs(joules-float(q['work_J']))<1e-6
        work.append(joules)
    print('hypothetical catch work J at factors 1.25, 2',round(max(work)*1.25,4),round(max(work)*2,4))
def numeric():
    baserows=read(G/'mass.csv')[:5]
    delta=read(E/'delta_mass.csv')
    before={r['pose']:state([r]) for r in baserows}
    after={r['pose']:state([r]+delta) for r in baserows}
    print('signed delta kg',round(state(delta)[0],7))
    for q in read(E/'vehicle.csv'):
        if float(q['hub_credit'])==0: assert max(abs(u-v) for u,v in zip(state([q]),after[q['pose']]))<1e-5
    for tag,scope,d in [('G47',before,[]),('EE48',after,[r for r in delta if r['item']!='panel_only'])]:
        report(tag,scope)
        m,x,y,z=state([read(G/'pod_kg.csv')[0]]+d)
        f=m*g*4.5;arm=y-128
        single=hypot(5000+1.5*f*arm/20,sqrt(3)*f)
        print('D pod, kg / lever mm / one screw equiv N',*[round(a,4) for a in (m,arm,single)])
if __name__=='__main__':numeric()
