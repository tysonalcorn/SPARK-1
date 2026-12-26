"""Charge-based correction. No hardware interface."""
import zipfile,csv,sys,math
from collections import defaultdict
from pathlib import Path
def calc(oc,P,R=.15):
 u=oc-.2
 return 2*P/(u+math.sqrt(u*u-4*R*P))
def rail(oc,arm,yaw,growth):
 # Conservative concurrent high branch loads, with protection drops
 p=[(arm+2+yaw)/.82,129.94871795/.81,54/.8]
 for v in [oc-.2]:
    for _ in range(80):
        i=[pp/(v-u)for pp,u in zip(p,[.14,.14,.13])]
        it=sum(i)+(10+growth)/v+.015
        nxt=oc-.2-.15*it
        if abs(v-nxt)<1e-10:break
        v=nxt
    assert abs(v-nxt)<1e-8
    return v-.14,it,i[0]
def write(n,a):
 with (o/(n+'.csv')).open('w',newline='')as f:
    w=csv.DictWriter(f,list(a[0])+['release'],lineterminator='\n');w.writeheader()
    for r in a:w.writerow({k:round(v,7)if isinstance(v,float)else v for k,v in r.items()}|{'release':0})
o=Path(sys.argv[1]);e=zipfile.ZipFile(sys.argv[4])
E='hardware/electrical/ee46/tables/'
def get(k):return list(csv.DictReader(e.read(E+k+'.csv').decode().splitlines()))
base=[r for r in get('ledger')if r['profile'].endswith('-future')]
a=[];b=[];c=[]
for condition,arm,yaw in [('warm-old',118,45.0836531),('warm-L23',180,45.0836531),('stress',240,75.9439833)]:
 for growth in [0,3,10]:
    lo,hi=41.,58.8
    for _ in range(60):
        p=(lo+hi)/2
        v,t,x=rail(p,arm,yaw,growth)
        if v>=40 and x<=9:hi=p
        else:lo=p
    for oc in (42,44,48,52,58.8):
        v,t,x=rail(oc,arm,yaw,growth)
        a.append(dict(case=condition,arm=arm,yaw=yaw,growth=growth,ocv=oc,terminal=v,total=t,
           AM_input=x,margin10=10-t,margin20=20-t,margin9=9-x,minoc_40V_9A=hi))
write('peak',a)
for oc in (42,48,52):
 for growth in [3,10]:
    z=defaultdict(lambda:[0,0,0,0,0])
    for q in base:
        k=(q['profile'].split('-')[0],q['route'],int(q['legs']),int(q['leg']))
        h=float(q['s'])/3600
        U,D=[calc(oc,float(q[t])+growth)for t in ('upper_W','drive_W')]
        w=z[k]
        w[0]+=h;w[1]+=h*U;w[2]+=h*D;w[3]=max(w[3],U);w[4]=max(w[4],D)
    w=defaultdict(list)
    for (mode,route,n,j),(h,U,D,mx,md)in z.items():
        meta=dict(mode=mode,route=route,n=n,j=j,OCV=oc,common_growth=growth)
        b.append(dict(**meta,h=h,upper_Ah=U,drive_Ah=D,upper_Wh=U*oc,drive_Wh=D*oc,phase_max_U=mx,phase_max_D=md,
           U_reserve_Ah=12-U,D_reserve_Ah=12-D,Umargin_65=10.4-U,Dmargin_65=10.4-D))
        w[mode,route,n].append((j,h*60,U,D))
    for (mode,route,n),seq in w.items():
        assert len(seq)==n
        seq.sort()
        for rate in (3.75,5.):
            # Efficiencies represented by effective Ah restored per bulk hour. No credit for final wait.
            charge=[max(u,d)*60/rate+30 for j,minutes,u,d in seq[:-1]]
            wait=sum(max(0,z-q[1]) for z,q in zip(charge,seq[1:-1]))
            operating=sum(q[1]for q in seq)
            U=max(q[2]for q in seq);D=max(q[3]for q in seq)
            c.append(dict(mode=mode,route=route,n=n,oc=oc,growth=growth,effective_A=rate,worst_U=U,worst_D=D,
              usable_margin_Ah=12-max(U,D),tighter_margin_Ah=10.4-max(U,D),power_on=operating,precharged=operating+20*(n-1),
              wait=wait,recycle=operating+20*(n-1)+wait,stopped=operating+20*(n-1)+sum(charge),
              hypothetical_dock=operating+12*(n-1)+sum(charge),duration_usable=int(max(U,D)<=12)))
write('amp_hours',b);write('continuity',c)
assert len(b)>200 and len(a)==45
print(len(a),len(b),len(c))
