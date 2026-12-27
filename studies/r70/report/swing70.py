# SPDX-License-Identifier: MIT
"""Independent S65 relaxed skew bounds and diagnostic witness audit.
No control software. Pass directory containing S65 output tables.
"""
import csv,math,sys
from pathlib import Path
from collections import Counter
from math import pi,cos,sin,degrees,radians
def table(n):
    with (Path(sys.argv[1])/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
# Scalar comparison of extremal derivatives, D in [301,707.4] mm.
# Classical fixed-step RK4, segment boundaries explicit.
def integral(a,b,u,fun,n):
    h=(b-a)/n
    for i in range(n):
        x=a+i*h
        k=h*fun(x,u)
        l=h*fun(x+h/2,u+k/2)
        p=h*fun(x+h/2,u+l/2)
        q=h*fun(x+h,u+p)
        u+=(k+2*l+2*p+q)/6
    return u
def solve(row,high,n):
    d=int(row['swing'])
    leaf=float(row['width'])+19.2
    bar=row['kind']=='bar'
    u=radians(float(row['initial_skew']))
    def f(v):return (max if high else min)(v/301,v/707.4)
    if not bar:u=integral(0,80*(1-cos(pi/6)),u,lambda t,u:f(d*cos(u)),n)
    start=degrees(u)
    for lo,hi in [(0,5),(5,15),(15,90)]:
        def rot(t,k):
            theta={0:pi/6,5:pi/4-3*t,15:0}[lo]
            speed=-240*sin(theta) if lo==5 else 0
            radial=leaf-65-80*cos(theta)
            if bar:radial,speed=.69*leaf,0
            return 1+f((190+d*speed)*cos(k)-d*radial*sin(k))
        u=integral(radians(lo),radians(hi),u,rot,(hi-lo)*n)
        if hi==15:mid=degrees(u)
    return start,mid,degrees(u)
def run():
    bounds={}
    data=table('variable')
    assert len(data)==30
    err=0
    for row in data:
        sol=[]
        for high in [False,True]:
            result=solve(row,high,16)
            suffix='max' if high else 'min'
            err=max(err,max(abs(y-float(row[x+'_'+suffix])) for x,y in zip(['press','t15','t90'],result)))
            assert max(abs(i-j) for i,j in zip(result,solve(row,high,16)))<.00025
            sol.append(result[2])
        travel=301*radians(max(0,88-sol[1],sol[0]-92))
        assert abs(travel-float(row['stroke_lower_mm']))<.0004
        if float(row['initial_skew'])==0:
            bounds[row['width'],row['swing'],row['kind']]=travel
    assert err<.00005
    print('30/30 orientation intervals. Max difference %.8f deg. Correction at full opening, neutral start mm'%err,{k:round(v,3) for k,v in bounds.items()})
    primary=table('primary')
    assert len(set(r['case'] for r in primary if float(r['volume_mm3'])>0))==len(primary)==200
    assert Counter(r['obstruction'] for r in primary)=={'leaf':136,'wall1':64}
    tilted=table('preangle')
    assert sum(int(r['aligned']) for r in tilted)==0 and sum(int(r['positive_hit']) for r in tilted)==59
    print('200 distinct reported intersections, 59/60 skew witnesses, no aligned end pose among those 60')
    # Compute continuous extrema across both lateral translation and ±2° heading.
    track=table('track')
    for d in (1,-1):
        for s in (1,-1):
            cells=[r for r in track if r['width']=='812.8' and r['kind']=='lever' and int(r['swing'])==d and int(r['hinge'])==s and float(r['h'])==930]
            assert len(cells)==6
            # f=263-A sin(beta)+B cos(beta). A=+/-687 dwarfs |B tan(beta)|.
            A=687*d
            values=[]
            for r in cells:
                B=s*(417.4-190*d)-float(r['y0'])
                assert abs(B*math.tan(radians(2)))<abs(A)
                angle=radians(float(r['heading']))
                t=263-A*sin(angle)+B*cos(angle)
                assert abs(t-float(r['lateral_mm']))<1e-6
                values.append(t)
            print('812.8 mm lever at 930 mm. swing, hinge, continuous offset interval',d,s,round(min(values),3),round(max(values),3))
    r=next(r for r in table('angled_release') if r['strategy']=='fixed' and float(r['seconds'])==.01)
    chord=2*math.hypot(687,90)*sin(radians(.01*(90-12)/5)/2)
    print('10 ms opening retreat chord at the lever center, one liner travel, reported intersection',round(chord,4),r['stroke'],r['common_mm3'])
    assert abs(float(r['arc'])-chord)<.001 and float(r['common_mm3'])>193
    ex=next(r for r in table('exception_exit') if float(r['mm3'] or 0)>0)
    assert ex['id']=='TR_pan' and float(ex['s'])==11.2
    print('First reported exit obstruction',ex['s'],ex['id'],ex['mm3'])
if __name__=='__main__':run()
