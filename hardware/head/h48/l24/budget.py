"""Exact S45 + EE46 participation, dimensional and load bounds only."""
from pathlib import Path
import hashlib, csv, math
from math import hypot,pi,sin,radians,sqrt
from collections import defaultdict
root=Path('../EE46-review-public')
def read(n,p='.',digest=None):
    path=Path(p)/(n+'.csv')
    if digest:assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    return list(csv.DictReader(path.open()))
def write(n,rs):
    with open(n+'.csv','w')as f:
        w=csv.DictWriter(f,list(rs[0]),lineterminator='\n')
        w.writeheader();w.writerows(rs)
ee=root/'ee46/tables'
change=read('inputs-change',digest='f78c97f8c8b3d1a96133b54184534e1a53837a11693a68e5f4c173b3a95de196')
phase=read('inputs-phase',digest='1a84fcc4cce7bbe6f69cb9c0fc6f5c42dc056693b23eb4ead7aacde39ea1ed2c')
ledger=read('inputs-ledger','.','458fdc762199333943d1326032fb54a5d77e25717079708122e21acf98261b4e')
a={x['id']:x['group']for x in read('L21-mass')}
C=read('centres');B=read('L23-centres')
m={x['id']:x for x in read('mass')}
rot=[x for x in C if m[x['id']]['scope']=='vehicle rotating'or a.get(x['id'])in('upper','spinning crown')or x['id'].startswith('split')]
mass=lambda c:sum(float(x['g'])for x in c)/1e3
mom=lambda c,s:sum(float(x['g'])*float(x[s])for x in c)/1e3
print('nominal',mass(C),[mom(C,s)/mass(C)for s in 'xyz'],'bench',sum(float(x['grams'])for x in read('table-mass')if x['scope']in ('bench','common'))/1e3)
ecc=hypot(mom(rot,'x'),mom(rot,'y'))/1e3
def j(x):
 a,b,z,A,B,Z=map(float,m[x['id']]['bounds'].split())
 return ((max(abs(a),abs(A))+.01)**2+(max(abs(b),abs(B))+.01)**2)*float(x['g'])/1e9
J=sum(map(j,rot))+.51*.04702**2+.122*.048**2+.605*.204**2
print('rot',len(rot),mass(rot),mom(rot,'z')/mass(rot),ecc,J,'provision',mass(rot)+.605)
R=[]
for kg,z in [(3.8,1086.5),(mass(rot)+.605,1086.5),(mass(rot)+.605,1130),(mass(rot)+.605+.51+.122,1086.5),(mass(rot)+.605+.51+.122,1130)]:
 fr=4.5*sqrt(2)*9.80665*kg;fa=5.5*9.80665*kg;e=50*sqrt(2)
 M=fr*(z-968.2)+fa*e
 E=fr+2*M/88;assert fa/E<1.5
 R.append(dict(kg=kg,z=z,radial=fr,axial=fa,yaw=fr*e/1000,M=M/1000,P0=E+.44*fa,precision=15500/(3*(E+.44*fa)),release=0))
write('bearing',R)
rs=[]
for r in read('L23-integration'):
 if r['model']!='FOUR'or r['pack']!='B60'or r['band']!='schedule':continue
 for scenario in ['S45','EE46']:
    add=change if scenario=='EE46'else []
    w=float(r['kg']);M=w+mass(C)-mass(B)+sum(float(x['kg'])for x in add)
    # pigtail shift +16.5
    p={s:(w*float(r[s])+mom(C,s)-mom(B,s)+sum(float(x[s])*float(x['kg'])for x in add)+(16.5*float(read('L23-allowance')[1][r['level']+'_kg'])if s=='z'else 0))/M for s in 'xyz'}
    rs.append(dict(source=scenario,pose=r['pose'],level=r['level'],load=r['load'],kg=M,**p,release=0))
write('platform',rs)
def panel(w,hot):
    if hot:return max(w+9,w/.82)
    d=[.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365]
    if w<46.08:return w+46.08*(1/.875-1)
    n=min(10,w/46.08);q=min(9,int(n));return w/(d[q-1]+(n-q)*(d[q]-d[q-1]))
def batt(w):
    i=2*w/(41.8+sqrt(41.8**2-.6*w));return i*42,41.8-.15*i
energy=[]
for mode in ['warm-grade','warm-future','stress-future']:
 hot=mode.startswith('stress')
 ke,ohm,eta,other=(.2421,.9140945,.85,10)if hot else(.269,.67969,.87,5)
 off=ecc if mode.endswith('grade')else .2687018
 grade=off*(9.80665*sin(radians(10))+.5)
 qs=[r for r in phase if r['separate']=='0'and r['profile']+'-'+r['hold']==mode]
 for plan,T,Bcoil in [('EE46',1.65,0),('spring_full',1.65,14),('spring_pwm',1.65,3.5),('ramp_pwm',grade+.19+.15+J*pi/3,3.5)]:
    data=defaultdict(lambda:[0,0,0,0,99,0,0])
    for r in ledger:
        if r['profile']!=mode:continue
        t=float(r['s']);on=int(r['yaw'])
        q=next(x for x in qs if x['phase']==r['stage']and x['yaw']==r['yaw']and abs(other+sum(float(x[s])for s in ('AM_in','HC_in','B5_in'))-float(r['upper_W']))<.0001)
        A=float(q['arm_W']);P=float(r['upper_W'])
        if Bcoil:
            yaw=(1.5*ohm*(T/ke)**2+T*pi/6)/eta if on else 0.
            P+=panel(A+2+yaw,hot)-float(q['AM_in'])+Bcoil/.8*on
        S=data[(r['route'],int(r['legs']),int(r['leg']))]
        w,v=batt(P)
        S[0]+=t;S[1]+=t*on;S[2]+=w*t/3600;S[3]+=float(r['drive_Wh'])
        S[4]=min(S[4],v);S[5]+=float(r['upper_Wh']);S[6]+=t*on*1.5*ohm*(T/ke)**2/3600
    for (route,n,l),(t,on,E,D,V,ref,heat) in data.items():
        if plan=='EE46':assert abs(E-ref)<.001
        # 1 release every 10 s of motion plus one per leg, not an observed event count
        count=math.ceil(on/10)+1
        extra=count*.22*(14-Bcoil)/.8/3600*1.1 if Bcoil else 0
        energy.append(dict(profile=mode,proposal=plan,route=route,legs=n,leg=l,seconds=t,yaw_s=on,move_Nm=T,amps=T/ke,copper_when_moving_Wh=heat,upper_Wh=E+extra,drive_Wh=D,upper_dispatch_margin=624-E-extra,stress_capacity_margin=540.8-E-extra,low_V=V,release=0))
write('energy',energy)
for r in energy:
 if r['profile'].endswith('future')and r['legs']==1:print(r['profile'],r['proposal'],r['route'],round(r['upper_Wh'],3))
