"""Recompute EE48 upper branch only. Freeze drive traces. No motor or battery control."""
import csv,math
from collections import defaultdict
def rows(k):return list(csv.DictReader(open(k+'.csv')))
def save(k,x):
 with open(k+'.csv','w')as f:
    w=csv.DictWriter(f,list(x[0])+['release'],lineterminator='\n');w.writeheader()
    for r in x:w.writerow(r|dict(release=0))
def am(p,m):
 if m=='stress':return max(p+9,p/.82)
 c=[.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365]
 if p<46.08:return p+46.08*(1/.875-1)
 a=min(10,p/46.08);b=min(9,int(a));return p/(c[b-1]+(a-b)*(c[b]-c[b-1]))
def point(p,oc=46,r=.15):
 a=oc-.2;i=2*p/(a+math.sqrt(a*a-4*p*r));return i,a-r*i
S=rows('stages');data=rows('EE-ledger');assert len(S)==len(data)==1246
phase={(r['profile'],r['phase'],r['yaw']):r for r in rows('EE-phase')}
J=defaultdict(list)
for r,t in zip(data,S):
 m=t['mode'];q=phase[m,r['stage'],r['yaw']];n=t['stage']
 assert n==r['stage'] and t['route']==r['route'] and abs(float(t['s'])-float(r['s']))<1e-5
 p=float(r['upper_W'])-float(q['AM_in'])+am(2+float(q['arm_W']),m)
 ref=float(r['upper_W'])-float(q['AM_in'])+am(2+float(q['arm_W'])+float(t['yaw_W']),m)+float(t['coil_W'])/.8
 assert abs(ref-float(t['U_W']))<.0001
 J[m,t['route'],int(t['n']),int(t['j'])].append((n,float(t['s'])/3600,int(r['yaw']),ref,p))
for m in ('warm','stress'):
 for j in range(1,4):
    J[m,'desk',4,j]=[q for q in J[m,'late',3,j]if q[0]not in ['review','authorized export','isolate']]+[q for q in J[m,'late',3,j]if q[0]=='isolate']
 J[m,'desk',4,4]=[q for n in ['start','review','authorized export','isolate'] for q in J[m,'late',3,3]if q[0]==n]
T=rows('EE48-legs')
R={(r['mode'],r['route'],int(r['legs']),int(r['j'])):r for r in T if r['source']=='B52'and r['Rph']=='0.04' and r['load']=='elastic'}
assert len(J)==len(R)
legs=[];summary=[];bank={}
# s1/2/3 are comparisons only. The full independent brake is energized for all modeled motion.
for lab,idle,moving,brake in [('EE48',0,0,0),('low',3,25,12.4),('nominal',6,50,12.4),('high',10,95,12.4),('continuous_release',6,50,12.4),('rated_current_sensitivity',10,196.8,12.4)]:
 agg=defaultdict(list)
 for key,tr in J.items():
    m,route,n,j=key
    duration=u=hot=time=0;minv=100;peak=0
    for stage,h,on,ref,p in tr:
        active=on or lab=='continuous_release'
        W=10+(ref if lab=='EE48'else p+(moving if on else idle)/(.90 if m=='warm'else .82)+brake*active/.8)
        i,v=point(W);duration+=h;u+=i*h;minv=min(v,minv);peak=max(peak,i)
        hot+=brake*active*h;time+=on*h
    if lab=='EE48':assert abs(u-float(R[key]['UA']))<.0001
    d=float(R[key]['DA'])
    legs.append(dict(option=lab,mode=m,route=route,n=n,j=j,minutes=60*duration,yaw_min=60*time,brake_Wh=hot,U_Ah=u,U_peak=peak,Umin_V=minv,drive_B52_elastic_R04_Ah=d,U_margin=18-u,D_margin=18-d))
    agg[m,route,n].append((duration,u,d,hot))
    bank[lab,key]=u
 for (m,route,n),records in agg.items():
    h,u,d,b=zip(*records)
    summary.append(dict(option=lab,mode=m,route=route,n=n,active_min=60*sum(h),Umax=max(u),Dmax=max(d),Uleft=18-max(u),Dleft=18-max(d),weak_margin=15.6-max(*u,*d),brake_Wh=sum(b)))
save('duty',legs);save('mission',summary)
pair=[]
for t in T:
 key=t['mode'],t['route'],int(t['legs']),int(t['j'])
 assert abs(bank['EE48',key]-float(t['UA']))<.0001
 u=bank['nominal',key];d=float(t['DA'])
 pair.append(dict(source=t['source'],Rph=t['Rph'],load=t['load'],mode=key[0],route=key[1],n=key[2],j=key[3],U_Ah=u,D_Ah=d,D_point=t['D_point'],overlap_only=int(u<=18 and float(t['DM'])>=0 and int(t['D_point']))))
save('EE48-combined',pair)
peak=[]
for r in rows('EE48-peak_upper'):
 label=r['label'];arm,previous=(180,45.0836531)if label=='warm' else (240,75.9439833)
 oc=float(r['OC']);res=float(r['R'])
 for k,w in [('reference',previous),('moving',50),('scale',196.8),('no_yaw',0)]:
    v=oc-.2
    for _ in range(100):
        pa=(arm+2+(w if k=='reference' else 0))/.82/(v-.14)
        pc=(129.94871795+(16.8 if k=='reference'else 0))/.81/(v-.14)
        pb=54/.8/(v-.13)
        py=0 if k=='reference' else (w/.82+(12.4/.8 if w else 0))/(v-.14)
        current=pa+pc+pb+py+13/v+.015;v=oc-.2-res*current
    if k=='reference': assert abs(current-float(r['total']))<.0001
    peak.append(dict(case=k,demand=label,oc=oc,r=res,input_A=current,drive_A=pa,head_A=pc,additional_A=py,weak_V=v-.14,margin_AM_A=9-pa,HC_A=5.1-pc,voltage_margin=v-.14-40))
save('peak',peak)
print(len(S),len(J),len(pair),len(peak))
