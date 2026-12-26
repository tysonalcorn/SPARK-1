"""Detached R1 inspection fixture sensitivity only. No load or handling authority."""
import csv, math
from itertools import product, permutations
from pathlib import Path
d=Path('../S50/studies/s50/station')
def rows(n):
    with (d/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def lump(data):
    m=sum(t[0] for t in data)
    return (m,*(sum(t[0]*t[i]for t in data)/m for i in (1,2,3)))
def record(a):return tuple(float(a[k])for k in ('kg','x','y','z'))
tray=[record({k.lower():v for k,v in r.items()}) for r in rows('inherited')]
bench=[record(r)for r in rows('r1/weights')]
assert len(tray)==62 and len(bench)==64
cases={'bare':tray,'existing reserve placed in nose':tray+[(2.1,226,0,313)]}
G=9.80665
print('masses kg fixture, tray, loaded, combined',*(round(lump(t)[0],6)for t in [bench,*cases.values(),bench+list(cases.values())[1]]))
lands={s+str(j):list(product(xx,(52*k,66*k)))for s,k in [('L',1),('R',-1)]for j,xx in enumerate([(-65,67),(103,257)])}
lands['C']=list(product((187,257),(-8,8)))
# Find supporting lines of all land corners. Minimize over any acceleration heading exactly.
def gap(data,loss,g):
    m,x,y,z=lump(data)
    corners=[p for label in lands if label not in loss for p in lands[label]]
    def clear(i,j):
        dx,dy=j[0]-i[0],j[1]-i[1]
        def cross(a,b):return dx*(b-i[1])-dy*(a-i[0])
        if min(cross(*k)for k in corners)<0:return math.inf
        return cross(x,y)/math.hypot(dx,dy)
    return min(clear(i,j) for i,j in permutations(corners,2))-g*(z-240)
A=rows('r1/rail-loss')
for r in A:
    lost=[k for k in lands if k.startswith(r['omitted'])]
    shift=gap(cases[r['boundary']],lost,float(r['rail_horizontal_g']))
    assert -1.e-7<float(r['support_margin_mm'])-shift<.032
for label,D in cases.items():
    print(label,'worst continuous margins mm single at 0.5g, whole side at rest, L1+C at 0.5g',*(round(v,5) for v in [min(gap(D,[k],.5)for k in lands),gap(D,['L0','L1'],0),gap(D,['L1','C'],.5)]))
# Recover four-corner reactions from rectangular symmetry. Set torsion null mode to zero for intact.
signs=list(product((-1,1),repeat=2))
F=[]
for D,loss,g,az,v in product(cases.values(),range(-1,4),(0,.5),range(0,360,15),(1,3)):
    m,x,y,z=lump(bench+D);W=m*G*v;h=z-208.25
    X=m*G*g*math.cos(math.radians(az));Y=m*G*g*math.sin(math.radians(az))
    a=((x-106)*W+X*h)/191;b=(y*W+Y*h)/137
    c=0
    if loss>=0:
        i,j=signs[loss];c=-(W+i*a+j*b)*i*j
    f=[(W+i*a+j*b+i*j*c)/4 for s,(i,j) in enumerate(signs) if s!=loss]
    F.append((min(f),max(f),math.hypot(X,Y),abs((x-106)*Y-y*X)/1000))
print('foundation cases / min max vertical N / max horizontal N / max yaw Nm',len(F),*(round((min if k==0 else max)(r[k]for r in F),6)for k in range(4)))
if (d/'r1/foundation.csv').exists():
    for r,f in zip(rows('r1/foundation'),F,strict=True):
        for i,k in enumerate(['weakest_N','largest_N','plane_N','yaw_Nm']):
            assert abs(f[i]-float(r[k]))<1.e-7
stress=6*27/((12.7-5.8)*9.525**2)
for r in rows('r1/impact'):
    m=lump(cases[r['load']])[0]
    f=m*G*(1+float(r['play_mm'])/float(r['stop_mm']))
    assert abs(f*stress-float(r['net_strip_MPa']))<1.e-6
for label,D in cases.items():
    m=lump(D)[0]
    peak=2*m*G*(1+2.35/.1)
    print(label,'triangular 0.10 mm peak N, strip MPa, surviving bolt N, minimum travel for 240 MPa mm',*(round(q,5)for q in [peak,peak*stress,peak*5.7,2.35/(240/(2*m*G*stress)-1)]))
T=rows('r1/thread-test')
print('negative tip floors',sum(float(r['tip_floor_mm'])<0 for r in T),'of',len(T),'min mm',round(min(float(r['tip_floor_mm'])for r in T),4))

