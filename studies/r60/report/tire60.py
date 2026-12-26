# SPDX-License-Identifier: MIT
"""G57B corner, fault and rise checks. Standard library, mm and N."""
import csv, math, sys
from pathlib import Path
D = (Path(sys.argv[1]) if len(sys.argv)>1 else Path('../G57/studies/g57')) / 'results'
def rows(name):
    with (D/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

B = {t['id']:tuple(map(float,t['bounds'].split())) for t in rows('station')}
def center(k,i):
    return (B[k][i]+B[k][i+3])/2

xF,xB = [center(n+'_tread',0) for n in ('LF','LB')]
wheelbase = xF-xB
R = center('LF_tread',2)
assert (R,xF,xB)==(75,176,-198) and B['LF_st0bolt'][2]==22
scenes = ('EE57_plus2','EE58_plus2')

def fault(t,s):
    # Two left tires, right backup and walking beam stop. Right primaries and both center catches absent.
    m,x,y,z,mr,rx,rz = [float(t[q]) for q in ('kg','x','y','z','beam','rx','rz')]
    W = 9.80665*m
    d = -math.radians(1.10)
    b = c = 0
    for _ in range(30):
        # Signed dx/dy -24/+24, ax/ay -0.10/+0.05 g. Right backup gap = 5.75+1+2.
        both = W*(y+24+(.05-c)*z+198)/434
        mid = W-both
        front = (W*(x-24-(.1+b)*z)-58*mid-xB*both)/wheelbase
        rear = both-front
        b = (rear-front)*s/(500*wheelbase)-d
        c = (8.75-front*s/500-(xF-58)*b-(xF+45)*d)/434
        a = -8.75-58*b+198*c
    torque = mr*9.80665*(rx+45-.1*(rz-47))-221*front+153*rear
    assert min(front,rear,mid,torque,a+58*b+198*c+8.75)>0
    r = R-B['RB_face'][2]
    clear = (a+b*xB+c*B['RB_face'][1]+R-r*math.hypot(1,b))/math.hypot(1,b,c)
    return clear,(a,b,c),front,rear,mid,torque/1000

def emit(title,*v):
    print(title,*[round(x,6) for x in v])

def root(fz):
    # RF upper +X bolt absent. Local axes X fore, Y outward and Z up.
    # Three surviving stations at (-43.5,-47),(-40,40),(43.5,-47) about axle.
    fx,fy,t = 600,250,236-125.2
    upper = (47*fy-(t*fz+75*fy))/87
    tension = (fy-upper+(t*fx-40*upper)/43.5)/2  # -X lower
    xc,zc = -40/3,-54/3
    polar = 2*(43.5**2+47**2)+2*40**2-3*(xc**2+zc**2)
    twist = (-75-zc)*fx+xc*fz
    shear = math.hypot(fx/3+(-47-zc)*twist/polar,fz/3-(-43.5-xc)*twist/polar)
    demand = math.hypot(.65*11600+1.5*tension,math.sqrt(3)*1.5*shear)
    return tension,shear,demand

def run():
    # 90 degree Ø13.50 face seat, Ø12 bolt head. Distance to the cone and axial correction.
    gap = abs(B['LF_face'][4])-abs(B['LF_st0bolt'][4])
    draw = (13.5-12)/2-gap
    emit('LF seat axial correction and cone-normal gap',draw,draw/math.sqrt(2))
    emit('pilot nominal / low gap, bolt intrusion / remaining to limit',46.05-46,46-46,209-199,211-209)
    check = next(t for t in rows('screw') if t['joint']=='right' and t['omitted']=='3'
                 and tuple(float(t[k]) for k in ('fx','fy','fz'))==(600,250,1500))
    emit('right root lower bolt tension, shear, equivalent N vs 11600',*root(1500))
    assert abs(root(1500)[2]-float(check['demand']))<1e-4
    lo,hi = 0,1500
    for _ in range(40):
        v = (lo+hi)/2
        if root(v)[2] >= 11600:
            hi = v
        else:
            lo = v
    emit('conditional vertical N at proof with same side loads and lost bolt',hi)
    for dr in (1,-1):
        r = next(t for t in rows('metal_sill') if float(t['direction'])==dr and float(t['yaw'])==0 and float(t['h'])==12.7)
        emit('direction, tabulated worst hull location and exact rigid clearance',dr,float(r['d']),float(r['witness_exact']))
    H = 12.7
    emit('tire first contact distance for upright square lip',math.sqrt(H*(2*R-H)))
    theta = math.asin(H/wheelbase)
    gap = R+(-45-xB)*math.sin(theta)+(47-R)*math.cos(theta)-38-H
    model = 47*math.cos(H/wheelbase)-45*math.sin(H/wheelbase)-xB*H/wheelbase-38-H
    emit('source transform and axle-centered exact pitch boss gaps',model,gap)
    emit('axle-centered after 1.50 and 1.60 mm equal tire settlement',gap-1.50,gap-1.60)
    for scene in scenes:
        t = next(r for r in rows('mass') if r['scenario']==scene)
        clear,q,*f = fault(t,1.5)
        emit(scene+' front rear backup N and stop Nm',*f)
        emit('plane and RB rim clearance mm',*q,clear)
        r = next(t for t in rows('residual') if t['scene']==scene and t['fault']=='arm_no_centers' and float(t['compression'])==1.5 and float(t['stroke'])==2)
        assert abs(clear-float(r['exact_low']))<1e-5
        lo,hi = 0.,1.5
        for _ in range(40):
            s = (lo+hi)/2
            if fault(t,s)[0]<0:
                hi = s
            else:
                lo = s
        emit('RB metal first at mm per 500 N in this fixed contact set',hi)

if __name__=='__main__':
    run()
