"""R57 EE54. Python 3, run in report. Numerical sensitivity only."""
from csv import DictReader
from pathlib import Path
from itertools import product, combinations
from math import sqrt,ceil
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else '../EE54/hardware/electrical/ee54')
def tab(key):
    with (root/'tables'/(key+'.csv')).open() as f:return list(DictReader(f))
def out(*v):print(*(round(x,5) if isinstance(x,float) else x for x in v))
def dc(q,w,extra=0):
    points=[(0,53),(1,51.6),(5,50.5),(10,48.35),(15,46.4),(18,45.1),(20,44.4),(25,42.3),(27,40.6),(29.281,37)]
    x=q/.75
    for (a,b),(c,d) in zip(points,points[1:]):
        if x<=c:
            v=b+(d-b)*(x-a)/(c-a)-2.2
            return (v+sqrt(v*v-4*w*(.07625+extra)))/2
    return 0
def run(route,leg,rail,opt='base',drift=0):
    charge=t=0.; reserve=None
    for row in phases:
        if row['route']!=route or row['j']!=str(leg):continue
        w=float(row[rail+'_W'])+drift
        if opt=='S51':w+=35.2/.85
        if opt=='L31':
            w+=255.08412884953574-(130.64871795/.81+81.4)
            w+=5+9.3*int(row['peak_yaw'])+74.1/.8*.175/60
        s=float(row['duration_s']);n=ceil(s)
        for _ in range(n):
            v=dc(charge,w)
            if v<39.2:return charge,reserve
            dq=w/v*s/n/3600
            if charge+dq>15.6 and reserve is None:reserve=(t+s/n*(15.6-charge)/dq)/60
            charge+=dq;t+=s/n
    return charge,reserve
def select(r):return r['mode']=='stress' and (r['n']=='1' or r['route']=='desk')
phases=[r for r in tab('phases') if select(r) and r['option']=='base']
for row in tab('mission'):
    a,b,n=row['option'],row['route'],int(row['j'])
    if not select(row) or row['env']!='cold' or a not in ('base','S51','L31') or n==4:continue
    if a=='S51' and b!='mixed3':continue
    u,d=[run(b,n,k,a if (k=='U')==(a=='L31') else 'base') for k in 'UD']
    reserve=min(x for x in (u[1],d[1],1e5) if x!=None)
    if b!='survey':assert max(abs(y[0]-float(row[k+'Ah'])) for y,k in zip((u,d),'UD'))<.001
    if reserve<1e5:assert abs(reserve-float(row['reserve_first']))<.10
    if b=='survey':out(a,'survey incomplete, first reserve min',reserve)
    else:out(a,b,n,'Ah U D',u[0],d[0],'reserve min',reserve if reserve<1e5 else '-')
# Permitted extra constant load for S51 before D alone reaches the energy threshold.
l,h=0.,10.
for _ in range(16):
    p=(l+h)/2
    if run('mixed3',1,'D','S51',p)[0]>15.6:h=p
    else:l=p
out('S51 extra D input W, min coil efficiency',l,35.2/(35.2/.85+l))
for model in ['stress','limit']:
    line=next(r for r in tab('boundary') if r['name']=='combined' and r['model']==model and r['point']=='plus10')
    w=float(line['total_W']);q=run('mixed3',1,'U','L31')[0]
    for f in [1,1.25]:
        v=dc(f*q,w);out('L31',model,'depth factor',f,'loaded V / A',v,w/v)
    out('L31',model,'source minimum V at 20 A and 86.25 mOhm',max(40,w/20)+.08625*min(20,w/40))
# Minimum front axle fraction and maximum individual reaction from support triangles.
def det(a,b,c):return (a[0]-c[0])*(b[1]-c[1])-(b[0]-c[0])*(a[1]-c[1])
rear=[(-202-x,-y) for x,y in [(29.36875,0),(-29.36875,0),(0,29.36875),(0,-29.36875)]]
def lever(r):return sqrt(r*r-(sqrt(r*r-15.875**2)-6.35)**2)
for row in tab('mass'):
    if row['case']!='park_test' or row['unit']!='5.0':continue
    W=9.80665*float(row['kg']);f=[];front=[]
    for dx,dy,(u,v),(j,k) in product((-24,0,24),(-24,0,24),rear,rear):
        c=(float(row['x'])+dx,float(row['y'])+dy)
        pts=[(176,236),(176,-236),(u,v+197),(j,k-197)]
        fractions=[]
        for i in combinations(range(4),3):
            a,b,d=[pts[x] for x in i]
            q=[det(p,r,c)/det(a,b,d) for p,r in [(b,d),(d,a),(a,b)]]
            if min(q)<-1e-8:continue
            fractions.append(sum(w for w,z in zip(q,i) if z<2))
            front.extend(w for w,z in zip(q,i) if z<2)
        f.append(min(fractions))
    mu=[1.5*((1-x)*lever(38.1)/(sqrt(38.1**2-15.875**2)-6.35)+.07)/x for x in f]
    # Torque held at each loaded corner. Effective Nm per phase Arms.
    K=.0884*.65*7360/247;A=1.5*W*(max(front)*lever(70)+4.9)*.001/K
    T=max(x*y for x,y in zip(mu,f))*W*.07
    b1=.06/.07/.65
    # 14 A card at 48 - 3.3 - 1.125 V. Controller outputs already include 90% efficiency.
    b2=.72/(K*K);maxT=(sqrt(b1*b1+4*b2*.9*610.05)-b1)/(2*b2)
    out(row['study'],'kg, grip passes, front Arms, rear Nm, single / equal W, fixed CG kg cap front 20.4 A / rear concentrated 610 W',
        W/9.80665,sum(m<=.60 for m in mu),A,T,*[(.72*(T/K)**2/n+T*.06/.07/.65)/.9 for n in [1,2]],W/9.80665*20.4/A,W/9.80665*maxT/T)
