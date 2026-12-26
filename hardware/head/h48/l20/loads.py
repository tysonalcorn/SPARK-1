"""Load and price screens with no approval. SI, N, mm where indicated."""
import csv,math
from itertools import product
from decimal import Decimal as D, ROUND_HALF_UP
import numpy as np
def read(n):return list(csv.DictReader(open(n+'.csv')))
def save(n,x):
    with open(n+'.csv','w')as f:
        t=csv.DictWriter(f,list(x[0]),lineterminator='\n');t.writeheader();t.writerows(x)
a=[]
for name,d,od,b,c,c0,kg in [('3515ATUU',35,95,15,17300,20900,.66),('5515ATUU',55,120,15,20100,27700,.96),('8022ATUU',80,165,22,51100,72000,2.63)]:
    for z in [892.5,906.1+b/2]:
        for r,offset,fw in product([1,math.sqrt(2)],[50,50*math.sqrt(2)],[1,1.5,3]):
            fa=5.5*9.80665*4.5;fr=fa*r;M=fr*(1086.5-z)+fa*offset
            e=fr+2*M/((d+od)/2);assert fa/e<1.5
            p=e+.45*fa;p0=e+.44*fa;fs=c0/(fw*p0)
            a.append(dict(bearing='CRBF'+name,kg=kg,z=z,Fr=round(fr,6),Fa=round(fa,6),offset=round(offset,5),fw=fw,M_Nm=round(M/1000,6),yaw_Nm=round(fr*offset/1000,6),Pr=round(p,4),P0r=round(p0,4),fs=round(fs,5),kg_bound_at3=round(fs*5.5/3,4),release=0))
save('selection',a)
for r in a:
    if r['fw']==3 and r['Fr']>310 and r['z']!=892.5:print(r['bearing'],r['offset'],r['fs'],r['kg_bound_at3'])
b=[]
for code,kg,h,t,p,k,R,loss in [('QTR160-17N',.665,17.5,4.1,6.2,.96,2.48,0),('QTR160-25N',1.144,25.5,9.4,12.4,1.92,3.46,0),('LSI152-29',.722,29,3.87,41.3,.865,0,(1.65/.486)**2)]:
    for f in [1,.5,.25]:
        b.append(dict(part=code,kg=kg,height=h,reference=t,peak=p,Arms=round(1.65/k,5),coldW=round(loss or 3*(1.65/k)**2*R,5),fraction=f,residual_at_1p65_Nm=round(t*f-1.65,5),release=0))
save('motors',b)
H=read('all-mass')
def mass(*roles):return sum(float(r['g'])for r in H if r['role']in roles)/1000
m=mass('upper','spinning hub','spinning lid','spinning crown')+.269
w=mass('spinning crown','upper')+.424487385+.27+.06
print('rotating before race and harness',m,'dock',w)
a=[]
for role,x,y,z,kg in [('four drive rail anchors',108,54,820,9),('four shoe stations',30,54,892.4,8.5053),('ISO adapter diagonal',31.5/math.sqrt(2),31.5/math.sqrt(2),964.7,w)]:
    for case in ['static','100N radial tool at 1219.2','4.5g simultaneous xyz']:
        W=kg*9.80665*(4.5 if case.startswith('4')else 1)
        lo=up=0
        for n in range(4):
            pts=list(product([-x,x],[-y,y]));pts.pop(n)
            I=np.linalg.inv(np.array([[1,p,q]for p,q in pts]).T)
            for sx,sy in product([-1,1],repeat=2):
                r=I@np.array([W,W*50*sx,W*50*sy])
                mom=0 if case=='static'else (W*(1086.5-z)if case.startswith('4')else 100*(1219.2-z))
                delta=np.linalg.norm(I[:,1:],ord=(1 if case.startswith('4')else 2),axis=1)*mom
                lo=max(lo,max(delta-r));up=max(up,max(delta+r))
        a.append(dict(role=role,case=case,x=x,y=y,z=z,assumed_kg=kg,one_missing_opening_N=round(lo,3),compression_N=round(up,3),release=0))
save('joints',a)
c=[]
for kg in [w,5.5]:
    for h in [0,100]:
        for mult in [1,4.5]:
            W=kg*9.80665*mult
            M=(W*50*math.sqrt(2)+h*(1219.2-918.2))/1000
            c.append(dict(mass_kg=round(kg,5),g=mult,tool_N=h,axial_N=round(W,4),max_Mxy_Nm=round(M,4),release=0))
save('holder',c)
