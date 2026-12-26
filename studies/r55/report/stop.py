"""SPARK-1 R55 independent L29 scalar bounds, Python 3. Digital only."""
from pathlib import Path
import csv
from math import sin, cos, pi, radians, degrees, sqrt, hypot, isclose
from collections import Counter
from itertools import product

def rows(name):
    with (Path('../L29') / (name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def eq(x,y):
    assert isclose(x,float(y),rel_tol=1e-8,abs_tol=1e-8), (x,y)

def load(r):
    m=float(r['mass'])
    F=m*9.81
    lat=hypot(4.5,4.5)*F
    axial=5.5*F
    moment=(lat*float(r['h'])+axial*float(r['e']))/1000
    torque=lat*float(r['e'])/1000
    return lat,axial,moment,torque

L=rows('loads')
for r in L:
    for k,x in zip(('Fr','Fa','M_Nm','yaw_Nm'),load(r)):
        eq(x,r[k])
    for x,k in [(10420,'Fr'),(23680,'Fa'),(320,'M_Nm')]:
        assert x>float(r[k])
lat,fa,M,T=load(L[1])
print('4.503 kg radial axial N / bending yaw Nm',*(round(v,5)for v in (lat,fa,M,T)))
print('separate radial axial moment ratios',*(round(v,4)for v in (10420/lat,23680/fa,320/M)))
print('minimum opposite reaction at radius 95.5 mm, N',round((M/.0955-fa)/2,3))
# Signed four-corner reactions from force and both moments. With four ideal
# supports the least-squares torsion mode is zero. With a loss, solve it
# by setting the missing corner to zero. Not a unilateral contact law.
sign=list(product((-1,1),repeat=2))
def worst(r,lost):
    lat,ax,M,T=load(r)
    x,y=[95.5*v/hypot(62,116) for v in [62,116]]
    peak=0
    for i in range(360):
        b,c=M*1000*cos(radians(i))/x,M*1000*sin(radians(i))/y
        d=0
        if lost>=0:
            sx,sy=sign[lost]
            d=-(ax+sx*b+sy*c)*sx*sy
        forces=[(ax+sx*b+sy*c+sx*sy*d)/4 for sx,sy in sign]
        if max(map(abs,forces))>peak:
            peak=max(map(abs,forces))
            case=i,forces
    return peak,case
R=rows('off-axis')
for a in R:
    r=next(r for r in L if r['mass']==a['mass'])
    n,case=worst(r,int(a['missing']))
    eq(n,a['max_static'])
    f=2*n*(1+float(a['gap'])/float(a['stroke']))
    eq(f,a['peak'])
    eq(f*13.5/11/14.2,a['one_M5_MPa'])
    if r==L[1] and a['missing']=='0':
        print('missing hook 0 gap / stroke / peak N / M5 MPa',a['gap'],a['stroke'],round(f,2),round(float(a['one_M5_MPa']),2))
print('one missing signed static reactions N',*[round(v,3) for v in worst(L[1],0)[1][1]])
print('reaction checks',len(R))
# Check yaw using work over the entire travel rather than integrating two independent distances.
# Brake acts only from engagement, T assists throughout.
p=pi/30
vlim=77*p
z=radians(33)
def coast_time(J,w,t,angle):
    return 2*angle/(sqrt(w*w+2*t*angle/J)+w)
def delay(J,w,t,b):
    # remaining permissible free travel after work at total angle z
    return coast_time(J,w,t,z-(t*z+.5*J*w*w)/b)
K=rows('braking29')
summary=Counter()
for r in K:
    J,rpm,d,t,b=map(float,[r[k]for k in ['J','rpm','lag','disturbance','brake']])
    w=rpm*p
    a=w*d+t*d*d/(2*J)
    eq(degrees(a),r['coast'])
    if a>=z:
        assert r['required_B']=='too late'
    else:
        eq((.5*J*w*w+t*z)/(z-a),r['required_B'])
    if b<=t:
        assert r['travel']=='unbounded'and r['inside']=='0'
        summary['unbounded']+=1
        continue
    angle=(.5*J*w*w+b*a)/(b-t)
    eq(degrees(angle),r['travel'])
    assert int(angle<z)==int(r['inside'])
    if angle>=z:summary['overtravel']+=1
    elif w+t*d/J>vlim:summary['inside_exceeds_77rpm']+=1
    else:summary['inside_both']+=1
print('braking rows',len(K),dict(summary))
D=rows('delay')
for r in D:
    J,rpm,t,b=map(float,[r[k]for k in ['J','rpm','dist','B']])
    eq(1000*coast_time(J,p*rpm,t,z),r['coast_to33_ms'])
    eq(1000*delay(J,p*rpm,t,b),r['delay_max_ms'])
print('delay rows',len(D))
J=min(float(r['J'])for r in K)
for rpm in [1,3]:
    w=rpm*p
    for t in [4.24,T]:
        cap=J*(vlim-w)/t
        print('rpm / assist Nm / delay to catalog 77 rpm ms / speed at 60 ms rpm',rpm,round(t,5),round(cap*1000,4),round((w+.06*t/J)/p,4))
    t=4.24
    for b in [6.3,9]:
        print('rpm / brake Nm / 33 degree limit ms / min with 77 rpm ms',rpm,b,round(delay(J,w,t,b)*1000,4),round(min(delay(J,w,t,b),J*(vlim-w)/t)*1000,4))
for x in rows('tab-load'):
    t,zdeg=float(x['torque']),float(x['free_deg'])
    E=t*radians(zdeg)
    eq(E,x['kinetic_J'])
    eq(2*(E/.0002+t/.072),x['peak_N'])
for span in [35,85]:
    E=4.24*radians(span)
    print('unbraked constant 4.24 Nm angle / external work J / one tab kN',span,round(E,4),round(2*(E/.0002+4.24/.072)/1000,4))
print('L29 tab rows checked',len(rows('tab-load')))

