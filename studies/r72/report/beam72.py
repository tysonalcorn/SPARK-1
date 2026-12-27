# SPDX-License-Identifier: MIT
"""Proof comparisons in N and mm. Uniform preload, ideal sharing, no thread or fatigue credit."""
from pathlib import Path
import sys,csv,itertools,math
def rows(name):
    with (Path(sys.argv[1])/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def close(a,b,eps=1e-4):assert abs(float(a)-b)<eps,(a,b)
def group(xy,vertical,mx,my,horz,torque,pry,proof):
    # Solve the normal-force plane in centroid axes. Solve in-plane shear independently.
    n=len(xy)
    cx,cy=[sum(q)/n for q in zip(*xy)]
    z=[(x-cx,y-cy)for x,y in xy]
    xx=sum(x*x for x,y in z)
    yy=sum(y*y for x,y in z)
    xy2=sum(x*y for x,y in z)
    a,b=mx-vertical*cx,my-vertical*cy
    det=xx*yy-xy2**2
    A=(a*yy-b*xy2)/det
    B=(b*xx-a*xy2)/det
    N=[vertical/n+A*x+B*y for x,y in z]
    tau=[math.hypot(horz/n+torque*y/(xx+yy),torque*x/(xx+yy)) for x,y in z]
    return max(math.hypot(.6*proof+pry*max(v,0),math.sqrt(3)*t) for v,t in zip(N,tau))
def remaining(xs,y,k):
    return [u for i,u in enumerate(itertools.product(xs,(-y,y))) if i!=k]
peaks={}
for q in rows('ties'):
    v=float(q['load'])
    e=float(q['edge'])+59
    h=int(q['sign'])*22000/75
    n=int(q['rows'])
    a=remaining([-22,22] if n==2 else [-22,0,22],11,int(q['missing']))
    couple=h*(e-sum(y for _,y in a)/len(a))
    load=group(a,-v,-120*h,-e*v,h,couple,float(q['pry']),11600)
    close(q['peak'],load)
    if 863<v<864:peaks[n]=max(peaks.get(n,0),load)
print('Matched 863 N challenge, four / six M6 ties %.3f / %.3f kN vs 11.600 kN.'%(peaks[2]/1000,peaks[3]/1000))
bounds=[]
for q in rows('roots'):
    p=remaining([-14,14],34,int(q['lost']))
    v,h,m,t=[float(q[k]) for k in ('f','factor','M','twist')]
    value=group(p,-v,m,0,h*44000/75,t,float(q['pry']),21200)
    close(q['peak'],value)
    bounds.append((q['lost']=='-1',value))
intact,failed=[max(value for keep,value in bounds if keep==state) for state in (True,False)]
print('Pivot M8 retained / missing %.3f / %.3f kN vs 21.200 kN. Missing one exceeds proof by %.2f%%.'%(intact/1000,failed/1000,100*(failed/21200-1)))
# Ties and anchor screens both matter. Failure of the common mount can defeat both roll stops.
g=next(r for r in rows('gap')if 685<float(r['radial'])<686 and r['edge']=='25'and r['nose']=='Al'and r['build']=='0.02')
f=float(g['radial'])
a=37.5
span=59.5
b=26.5
R=f*(1+a/span)
S=math.pi*20**4*205000/64
I=math.pi*(37.6**4-32**4)*70000/64
tip=45*((a*span/3+10.55*(a-10.55/2))*f/S+R*(b**2/2+b**3/(3*span))/I)
budget=.05-.0138-.02
close(g['spare'],budget-tip)
print('Al register at %.2f N, residual %.3f micrometres. Linear edge zero %.1f N.'%(f,1000*(budget-tip),f*budget/tip))
slot=2.42-.25-2*math.hypot(61,10)*math.sin(math.pi/180)
print('Allowance left at 2 deg after 0.25 mm stack %.4f mm.'%slot)
assert slot<.013 and tip>budget and intact<21200<failed and peaks[2]>11600>peaks[3]
print('Selected reaction inputs only. No proof of preload, slip, joint stiffness or independence.')
