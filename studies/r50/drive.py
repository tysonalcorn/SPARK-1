# SPDX-License-Identifier: MIT
"""G46/S46 independent digital checks. Python 3.11 and CadQuery 2.7. Run python drive.py."""
from pathlib import Path
from math import sqrt, hypot, sin, tan, radians, degrees, atan2
from itertools import product, combinations
from zipfile import ZipFile
from io import BytesIO
import csv
import cadquery as cq
R=Path(__file__).resolve().parents[1]
G=R/'G46/studies/g46/results'
S=R/'S46/studies/s46'
def rows(p):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def solids(stream,names):
    return dict(zip(names,cq.Shape.importBrep(BytesIO(stream)).Solids(),strict=True))
gear=solids((G/'gear.brep').read_bytes(),[r['id'] for r in rows(G/'gear.csv')])
def envelope(b):
    t=b.BoundingBox()
    return (t.xmin,t.ymin,t.zmin,t.xmax,t.ymax,t.zmax)
def vol(s,t):
    return sum(abs(r.Volume()) for r in s.intersect(t).Solids())
for filename,N in [('results/S46-full.zip',2035),('split/S46-split.zip',2063),('split/electrical-alternate.zip',2077)]:
    with ZipFile(S/filename) as a:
        asm=solids(a.read('assembly.brep'),a.read('order.txt').decode().splitlines())
    assert len(asm)==N
    different=[k for k in gear if k not in asm or abs(asm[k].Volume()-gear[k].Volume())>.001 or max(abs(a-b) for a,b in zip(envelope(asm[k]),envelope(gear[k])))>1e-4]
    print(filename,N,'gear bounds or volume change from',len(gear),different)
    for side,sgn in [('L',1),('R',-1)]:
        wall=asm[side+'wall']
        group={k:b for k,b in asm.items() if k.startswith(side+'backup_')}
        head=group[side+'backup_inboard']
        stub=group[side+'backup_stub']
        roller=group[side+'backup_HTH']
        bore=cq.Solid.makeCylinder(13.1499,11,(25.2,115*sgn,42),(0,sgn,0))
        assert vol(bore,wall)<1e-5
        ends=[sum(vol(b.translate((0,sgn*dist,0)),wall) for b in group.values()) for dist in (0,1,5,10,15,22.1)]
        assert max(ends)<1e-5
        print(side,'roller floor, M12 head OD, head-wall and head-stub min gaps, max wall intrusion on outward samples mm3',*[round(q,5) for q in (envelope(roller)[2],head.BoundingBox().xlen,head.distance(wall),head.distance(stub),max(ends))])
    del asm

# Independent supporting-line test. Coordinates centered between axles.
g=9.80665
primary={(i,j):(189*i,236*j) for i,j in product((-1,1),repeat=2)}
def edges(points):
    for (x,y),(a,b) in combinations(points,2):
        nx,ny=y-b,a-x
        norm=hypot(nx,ny)
        nx,ny=nx/norm,ny/norm
        gap=[nx*(xx-x)+ny*(yy-y) for xx,yy in points]
        if min(gap)<-1e-7 and max(gap)>1e-7:continue
        if min(gap)<-1e-7:nx,ny=-nx,-ny
        yield x,y,nx,ny
def screen(row,sx,sy,acc,F,catch=True):
    mass,x,y,z=(float(row[k]) for k in ('kg','x','y','z'))
    points=[p for k,p in primary.items() if k!=(sx,sy)]
    lever=(236*sx*38.2+189*224.2)/hypot(236,189)
    reach=hypot(lever,3)
    if catch: points.append((38.2+sx*236*(reach-lever)/hypot(236,189),sy*(224.2+189*(reach-lever)/hypot(236,189))))
    static=min((x+13-X)*a+(y-Y)*b-24*(abs(a)+abs(b)) for X,Y,a,b in edges(points))
    return static-(z+4)*(.01+acc+(3/reach if catch else 0))-1.5*1219.2*F/(mass*g)
M=[r for r in rows(G/'final_mass.csv') if r['scope']!='no_reserve_credit']
A=rows(G/'azimuth.csv')
assert len(A)==320
for q in A:
    m=next(r for r in M if all(r[k]==q[k] for k in ('pose','shoulder','scope')))
    assert abs(screen(m,*map(float,[q[k] for k in ('sx','sy','ax','contact')]))-float(q['margin']))<1e-5
D=[dict(r,kg=r['S46D_kg']) for r in rows(S/'results/electrical-totals.csv')]
for title,ms in [('G46',M),('S46-D80 parked',D[:1]),('S46-D90 sensitivity parked',D[1:])]:
    for acc,F,c in [(0,0,True),(.05,0,True),(.10,0,True),(0,22.2,True),(0,0,False)]:
        a=[screen(m,*xy,acc,F,c) for m in ms for xy in primary]
        print(title,acc,F,'catch',c,'min mm',round(min(a),4),'negative',sum(j<0 for j in a),'/',len(a))
for q in D:
    m,x,y,z=map(float,(q['kg'],q['x'],q['y'],q['z']))
    # A lost front-right contact, with nominal CG and no acceleration or slope.
    gap=((x+13)*236-y*189)/hypot(236,189)
    fr=min((x+202)/378,(236-y)/472)
    torque=lambda f:1.5*m*g*(f*sqrt(2*.0675*.00635-.00635**2)+.055*.0675/4)
    print('S46-D shoulder',q['joint_mm'],'no roller front-right loss miss mm',round(gap,3),'FR share limit',round(fr,6),'critical share',round((23.6-torque(0))/(torque(1)-torque(0)),6),'Nm at share .53',round(torque(.53),3))
loss=rows(G/'loss.csv')
q=max((r for r in loss if float(r['ax_g'])==0),key=lambda r:float(r['factored05mm_N']))
print('preliminary impact force from stored energy and roller reaction N',1.5*(float(q['roller_N'])+float(q['J'])/.0005))
for skew in [0,10,15]:
    # Minimum near first tire contact or bottom casing. Use a finer independent 0.01 mm search.
    R=65.5
    lateral=110.8
    rise_at=lambda d:max(0,6.35+sqrt(max(0,R*R-d*d))-R)
    diff=lateral*tan(radians(skew))
    gaps=[R+rise_at(i/100)-sqrt(max(0,57.5**2-max(0,i/100-diff)**2))-6.35-lateral*sin(radians(1)) for i in range(10001)]
    print('sill deg',skew,'min mm',round(min(gaps),5))
R=.261
t=.06/(.35*g*.447*(1+(R/.18)**2))
yaw=degrees(.06*R/(.18**2+R**2))
print('rail zero ms, yaw deg/s, additional 50 ms mismatch drift deg, static yaw Nm',1000*t,yaw,(.05-t)*yaw,1.5*(110*g*.01*R+22.2*(.236+.345)))
# M6 sensitivity single effective, 70%, 7 mm toe and full preload addition.
F=110*g*.7*1.5
for share in [.75,1]:
    H=F*.118/.095*share
    bolt=hypot(5000+F*(118-7)/7*1.5*(1-share),sqrt(3)*hypot(.6*F,H))
    print('tie share',share,'M6 equiv N',round(bolt,2),'open cheek flex mm',round(H*78**3/(3*69000*52*10**3/12),4))
