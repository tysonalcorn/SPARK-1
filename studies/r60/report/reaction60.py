"""G57B unilateral contact residuals and most adverse rigid wheel-face gap.
Pass the G57 results directory and extracted comparison table. No hardware access.
"""
from pathlib import Path
import sys,csv,itertools,math
from collections import Counter
p=Path(sys.argv[1])
def rows(f):
    return list(csv.DictReader(Path(f).open()))
t=next(r for r in rows(p/'mass.csv')if r['scenario']=='EE58_plus2')
m,x,y,z,mb,xb,zb=(float(t[k])for k in ('kg','x','y','z','beam','rx','rz'))
W=m*9.80665
X=(176,176,-198,-198,181,-206,58,58)
Y=(236,-236,236,-236,-5,-5,198,-198)
P=(221,0,-153,0,0,0,0,0)
count=Counter()
seen=set()
worst=[0.]*4
witness=[]
for r in rows(sys.argv[2]):
    if r['scene']!='EE58_plus2' or r['fault'] not in ('LF','RF','LB','RB'):continue
    dx,dy,u,v,f,h=(float(r[k])for k in ('dx','dy','ax','ay','compress_mm_at_500N','recess'))
    key=(r['fault'],dx,dy,u,v,f,h)
    assert key not in seen and r['solved']=='1'
    seen.add(key)
    gone=('LF','RF','LB','RB').index(r['fault'])
    a,b,c,d=map(float,r['q'].split())
    force=list(map(float,r['forces'].split()))
    assert force[gone]==0 and min(force)>=0
    # Source stores moments at the beam stops in N mm, not normal loads in N.
    q=force[:8]
    res=[sum(q)-W,
         sum(t*n for t,n in zip(X,q))-W*(x+dx+(u-b)*z),
         sum(t*n for t,n in zip(Y,q))-W*(y+dy+(v-c)*z),
         sum(t*n for t,n in zip(P,q))+force[8]-force[9]-mb*9.80665*(xb+45+u*(zb-47))]
    worst=[max(i,abs(j))for i,j in zip(worst,res)]
    gap=[a+b*i+c*j+d*k+rise+(h if idx>=4 else f*q[idx]/500)
         for idx,(i,j,k,rise)in enumerate(zip(X,Y,P,(0,0,0,0,4,3.5,5.75,5.75)))]
    gap.extend([math.radians(1.1)+d,math.radians(1.1)-d])
    assert all(g>=-2e-6 and (n<=1e-3 or abs(g)<2e-6) for i,(g,n)in enumerate(zip(gap,force))if i!=gone)
    count[r['fault']]+=float(r['clear'])>0
    if r['first']=='LF_face':
        # Independent exact vertical support function of the installed cylindrical face.
        D=b+d
        elev=75+a+45*d+D*176+min(c*189,c*199)-61*math.hypot(1,D)
        witness.append(elev/math.sqrt(1+D*D+c*c))
assert len(seen)==384 and all(i==96 for i in count.values())
assert worst[0]<.001 and max(worst[1:])<.15
print('positive supplied metal clearances by single loss',sorted(count.items()))
print('maximum force N and three moment Nmm residuals from rounded source',*[round(i,5)for i in worst])
actual=min(witness)
rmin=min(float(r['exact_low'])for r in rows(p/'residual.csv')if r['scene']=='EE58_plus2'and r['fault']in count)
assert abs(actual-rmin)<1e-5,(actual,rmin)
print('LF face exact independent low mm',round(actual,6))
for c in (0,.5,2.):
    group=[r for r in rows(p/'pose_transfer.csv')if float(r['crush'])==c]
    if group:print('S54-K transferred poses only',c,len(group),'metal hits',sum(float(r['mm'])<0 for r in group),'min mm',round(min(float(r['mm'])for r in group),5))

