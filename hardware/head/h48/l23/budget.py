"""L23 independent thermal, inertia and mission sensitivity, continuous yaw remains inhibited."""
from core import *
from math import hypot,sin,radians,pi,exp,sqrt
def table(s):return list(csv.DictReader(open(s+'.csv')))
old={x['id']:x['group']for x in table('L21-mass')}
m={x['id']:x for x in table('mass')}
C=table('centres')
rot=[x for x in C if m[x['id']]['scope']=='vehicle rotating'or old.get(x['id'])in('upper','spinning crown')or x['id'].startswith('split')]
assert len(rot)==610
ecc=hypot(*[sum(float(u['g'])*float(u[a])for u in rot)/1e6 for a in 'xy'])
total=sum(float(u['g'])for u in C)/1e3
M=[sum(float(u['g'])*float(u[a])for u in C)/1e3 for a in 'xyz']
print('module',total,[t/total for t in M],(M[2]-300*total)/1000)
def j(x):
 a,b,z,A,B,Z=map(float,m[x['id']]['bounds'].split())
 return ((max(abs(a),abs(A))+.01)**2+(max(abs(b),abs(B))+.01)**2)*float(x['g'])/1e9
J=sum(map(j,rot))+.51*.04702**2+.122*.048**2+.605*.204**2
nm=ecc*(9.80665*sin(radians(10))+.5)
print('moving bound',len(rot),ecc,nm,J,'0.5 s ramp',nm+.19+.15+J*pi/3)
# Nominal geometry and scenario provisions. These provisions are not installed item weights.
allow=[('ring_with_leads',.15,.28,.45,821,'geometry sensitivity, no catalog mass'),('motor_pigtails',.035,.063,.095,898,'prior lead allocation'),('encoder_mount',.045,.09,.18,951,'clearance and type open'),('dedicated_catch',.09,.25,.55,961,'independent axial catch not designed'),('drive_protection',.09,.20,.42,420,'driver and remote cutoff, outside head'),('retainers_and_restraints',.035,.08,.16,940,'clamps, shims, dedicated cable restraint'),('finish',.008,.016,.030,1035,'head finish only'),('thermal',.05,.15,.35,906,'one of S44 thermal allowances')]
save('allowance',[dict(group=t,low_kg=a,mid_kg=b,high_kg=c,z=z,note=n,release=0)for t,a,b,c,z,n in allow])
tr=[];base=next(x for x in table('s44-module')if x['group']=='L21'and x['scenario']=='mid')
for r in table('s44-ref'):
 if float(r['added_head_kg']):continue
 w=float(r['kg']);z=float(r['z'])
 b=table('L22-centres')
 w0=w-sum(float(i['g'])for i in b)/1000
 mom0=w*z-sum(float(i['g'])*float(i['z'])for i in b)/1000
 for d,level in enumerate(['geometry','low','mid','high']):
    for brake in [0,.67,.81]:
        # S44 generic thermal reserve already included. Move one 150g share from Z600 to Z906 for these comparisons.
        ex=[(a[d],a[4])for a in allow if d and a[0]!='thermal']+[(brake,938)]
        if d:ex+=[(.15,906),(-.15,600)]
        add=sum(n for n,q in ex)
        moments=sum(n*q for n,q in ex)
        W=w0+total+add;Z=(mom0+M[2]+moments)/W
        tr.append(dict(pack=r['pack'],pose=r['pose'],band=level,brake=brake,head_including_thermal_kg=total+sum(a[d]for a in allow if d and a[0]!='drive_protection')+brake,added_to_grown_vehicle_kg=add,kg=W,z=Z,excess_kg_m=(Z-300)*W/1000,kg_over_110=W-110,release=0))
save('S44-transfer',tr)
print('transfer',[(x['pack'],x['pose'],round(x['kg'],2),round(x['z'],2))for x in tr if x['band']=='mid'and x['brake']==0])
def amin(w,stress):
    if stress:return max(w+9,w/.82)
    D=[.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365];f=46.08
    if w<f:return w+f*(1/D[0]-1)
    n=min(10,w/f);i=min(9,int(n))
    return w/(D[i-1]+(n-i)*(D[i]-D[i-1]))
def feed(w):
    a=41.8;cur=2*w/(a+sqrt(a*a-.6*w))
    return cur*42,a-.15*cur
def phase(p):
 return [x for x in table('EE45-phase')if x['profile']==p and x['hold']=='grade'and x['separate']=='0']
data=[];temps=[];peaks=[]
for p in ['warm','stress']:
 stress=p=='stress'
 kt,res,eta,extra=(.2421,.9140945,.85,10)if stress else(.269,.67969,.87,5)
 Q=phase(p)
 assert len(Q)==30 and sum(float(x['sec'])for x in Q if int(x['yaw']))==5892
 for stage,load,hold,bw,bi in [('EE45',1.65,nm+.15,0,0),('zero_hold',1.65,0,0,0),('slow',nm+.19+.15+J*pi/3,nm+.15,0,0),('loss',.95,nm+.15,0,0),('future',1.65,.2687018*(9.80665*sin(radians(10))+.5)+.15,0,0),('size90',nm+.19+.15+J*pi/3,0,8,71.6),('size100',nm+.19+.15+J*pi/3,0,9.3,83.4)]:
    a=load/kt;b=hold/kt
    drive=(1.5*res*a*a+load*pi/6)/eta;stand=1.5*res*b*b/eta
    for split in [0,1]:
        E=E2=0;V=99
        for r in Q:
            on=int(r['yaw'])
            arm=float(r['arm_W']);idle=extra+float(r['HC_in']);aux=float(r['B5_in'])
            P=amin(arm+2+(drive if on else stand),stress)+idle+(0 if split else aux)+(bw/.80 if on else 0)
            x,v=feed(P)
            if on and bi:
                seconds=float(r['sec'])*120*.14/5892
                x1,v1=feed(P+(bi-bw)/.80)
                E+=(x1-x)*seconds/3600;V=min(V,v1)
            E+=x*float(r['sec'])/3600;V=min(V,v)
            if split:E2+=feed(aux+1)[0]*float(r['sec'])/3600
        data.append(dict(profile=p,case=stage,split=split,hold_Nm=hold,move_Nm=load,stand_A=b,drive_A=a,hold_W=stand,drive_W=drive,brake_release_W=bw,brake_inrush_W=bi,coil_Wh=(bw*5892+(bi-bw)*120*.14)/3600,N40_Wh=E,margin_Wh=1152-E,N10_margin_Wh=288-E2 if split else '',phase_min_V=V,release=0))
        if stage=='EE45'and not split and not stress:assert abs(E-1215.92323608)<.0001
    # Challenge simultaneous load with EE45 peak estimate, move/hold comparison only. Peak request tracks the 180W arm.
    q=next(x for x in table('EE45-peak')if x['topology']=='panel'and x['mode']==p and x['path']=='target'and float(x['arm_W'])==180 and x['split']=='0')
    for coil in set((bw,bi)):
        P=float(q['P_W'])-amin(float(q['AM_W']),stress)+amin(180+drive+2,stress)+coil/.80
        peaks.append(dict(profile=p,case=stage,coil_W=coil,primary_W=P,V=feed(P)[1],DC24_margin_W=float(q['margin24'])-coil,release=0))
    for tau in [60,300,1200]:
        Ta,Rth,scale=(40,3,1.1)if stress else(25,1.84,1)
        mx=T=Ta
        for x in Q:
            q=1.5*(a if int(x['yaw'])else b)**2*.55*scale
            d=1-.00393*Rth*q;eq=(Ta+Rth*q*(1-.00393*25))/d
            T=eq+(T-eq)*exp(-d*float(x['sec'])/tau);mx=max(mx,T)
        temps.append(dict(profile=p,case=stage,tau=tau,motor_only_peak_C=mx,above85=int(mx>85),steady_winding_C=Ta+(1.5*a*a*res)*Rth,current_above_screen=int(a>5.4),release=0))
save('mission',data);save('temperature',temps);save('peak',peaks)
for q in data:
 if q['profile']=='warm'and q['split']==0:print(q['case'],[round(q[k],3)for k in ['drive_A','drive_W','hold_W','margin_Wh','phase_min_V']],round(max(x['motor_only_peak_C']for x in temps if x['profile']=='warm'and x['case']==q['case']),2))
