"""R51 offline audit. Standard library only, adjacent EE48 and G47 extractions."""
from pathlib import Path
import csv, hashlib, math
from functools import lru_cache
root=Path(__file__).resolve().parents[1]
g=root/'G47/studies/g47'
e=root/'EE48/hardware/electrical/ee48'
def rows(name,d=e/'tables'):
    with (d/(name+'.csv')).open(newline='') as f: return list(csv.DictReader(f))
def check(r,**kw):
    for k,x in kw.items():
        assert abs(float(r[k])-x)<2e-5,(k,r[k],x)
assert hashlib.sha256((e/'phase.csv').read_bytes()).hexdigest()=='f7e23f2c74ca9d47084c4b2597f606c32440a25123f4160d6b050ebece38bf86'
@lru_cache(None)
def amp(P,E=46,R=.15):
    lo,hi=0,(E-.2)/(2*R)
    assert hi*hi*R>=P
    for _ in range(52):
        i=(lo+hi)/2
        if (E-.2-R*i)*i<P:lo=i
        else:hi=i
    return i
# Independent reassembly of the mixed and whole-route traces, including fractional yaw duty.
ph=rows('phase',e)
watts={(q['mode'],q['event']):float(q['W'])for q in rows('duty') if q['split']=='rigid'and q['Rph']=='0.12'}
def profile(mode,route,n,j,E=46):
    hot=mode=='stress'
    seq=[x for x in ph if x['profile']==mode]
    hours=ua=da=0
    for r in seq:
        k=r['phase'];t=float(r['sec'])
        if route.startswith('mixed'):
            m=int(route[-1])
            hourly={'interroom':900,'moving scan':600,'localize':180,'quality check':240,
                'door contact':120,'door path':240,'pivot':120,'restart':180,'button':60,
                'retreat':180,'hold':780}
            total={'start':180,'isolate':120,'authorized export':300,'hold':-600}.get(k,0)+m*hourly.get(k,0)
            t*=total/sum(float(x['sec'])for x in seq if x['phase']==k)
        elif route=='desk' and j==4:
            if k not in ('start','review','authorized export','isolate'):continue
        else:
            count=3 if route=='desk' else n
            def share(a):return a*j//count-a*(j-1)//count
            if k in ('review','authorized export'): t*=route!='desk' and j==n
            elif k=='restart':t=30*(share(111)+4*(j>1))
            elif k in ('button','car approach','car path','car sill','ride and wait'):t*=share(3)/3
            elif k=='hold' and route in ('desk','late'):t*=j==count
            elif k not in ('start','retreat','localize','isolate'):
                t=t/count+int(j>1)*{'interroom':480,'quality check':120}.get(k,0)
        yaw=int(r['yaw'])
        a=2+float(r['arm_W'])+yaw*float(r['yaw_W'])
        if hot:p=max(a+9,a/.82)
        elif a<46.08:p=a+46.08/7
        else:
            x=a/46.08-1;i=int(x);eta=[.875,.915,.925,.935,.9375,.94]
            p=a/(eta[i]+(x-i)*(eta[i+1]-eta[i]))
        p+=float(r['HC_in'])+float(r['B5_in'])+yaw*17.5+10+(10 if hot else 5)
        hours+=t/3600
        ua+=t/3600*amp(p,E)
        if (route,j)!=('desk',4): da+=t/3600*amp(watts[mode,k],E)
    return 60*hours,ua,da
legs={}
for q in rows('legs'):
    if (q['source'],q['load'],q['Rph'])!=('B52','rigid','0.12'):continue
    key=(q['mode'],q['route'],int(q['legs']))
    j=int(q['j']); t,u,d=profile(*key,j)
    check(q,minutes=t,UA=u,DA=d,UM=18-u,DM=18-d)
    legs.setdefault(key,[]).append((t,u,d))
for q in rows('choices'):
    if q['Rph']!='0.12':continue
    seq=legs[q['mode'],q['route'],int(q['legs'])]
    _,U,D=zip(*seq); cap=20 if q['pair']=='C20_pair' else 30
    check(q,U_margin=.60*cap-max(U),D_margin=.60*cap-max(D),minsafety_Ah=.52*cap-max(max(U),max(D)))
print('matched legs',sum(map(len,legs.values())))
for key,seq in legs.items():
    t,u,d=zip(*seq)
    print(*key,*(round(v,4) for v in (sum(t),max(u),max(d))))
for E in [42,46,52]:
    _,u,d=profile('stress','mixed3',1,1,E)
    _,u4,d4=profile('stress','mixed4',1,1,E)
    if E==42:
        old=next(q for q in rows('legs',g/'input') if (q['case'],q['mode'],q['route'],q['Uoc'],q['extra_coil'])==('A','stress','mixed4','42','14'))
        check(old,U_Ah=u4)
    print('flat V, stressed 3h U/D, 4h U/D',E,*(round(x,4)for x in (u,d,u4,d4)))
# Ideal paired charging, no taper credit. A charger cannot serve two depleted packs simultaneously.
def elapsed(seq,sets,queue,ready_first=False):
    dock=[0.,0.];available=[[0.,0.]for _ in range(sets)]
    now=0;overlap=[]
    for j,(mins,u,d) in enumerate(seq):
        pair=available[j%sets]
        if j:now=max(now,*pair)+30 if ready_first else max(now+30,*pair)
        now+=mins
        for k,charge in enumerate([u,d]):
            requested=now+30
            if j<len(seq)-1 and dock[k]>requested:overlap.append(round(dock[k]-requested,3))
            start=max(requested,dock[k]) if queue else requested
            pair[k]=dock[k]=start+charge*16+30
    return now,overlap
for q in rows('service'):
    if q['load']!='rigid':continue
    key=q['mode'],q['route'],int(q['legs'])
    seq=legs[key];count=int(q['sets'])
    t,over=elapsed(seq,count,False)
    check(q,elapsed_min=t)
    if key==('stress','desk',4):
        print(count,'set(s) desk, published, queued, ready before swap, overlaps',round(t,3),
            round(elapsed(seq,count,True)[0],3),round(elapsed(seq,count,True,True)[0],3),over)
# Compare simultaneous rail, envelope and sill constraints.
for r in rows('peak_upper'):
    V,R=float(r['OC']),float(r['R'])
    P=(317.9439833 if r['label']=='stress' else 227.0836531)/.82
    l,h=24,V
    for _ in range(50):
        v=(l+h)/2
        i=(P+146.74871795/.81)/v+67.5/(v+.01)+13/(v+.14)+.015
        if v+.34+R*i>V:h=v
        else:l=v
    check(r,total=i,AM=P/v,weak=v)
    if V==46 and R in (.15,.22) and r['label']=='stress':print('stress upper',R,round(i,4),round(P/v,4),round(v,4))
q=rows('vehicle')[0]
m,x,y=[float(q[h])for h in ('kg','x','y')]
f=.5+(x+13)/378
c=min(f,.5-y/472)
F=1.5*m*9.80665
a=F*math.sqrt(.00635*(.135-.00635))
torques=[a*c+F*.055*.0675,a*(f-c)]
P=160+(sum(torques)*.06/.0675/.78+3*.24*sum((t*68.4/75)**2 for t in torques))/.85
for E,R in [(46,.15),(44,.22)]:
    i=amp(P,E,R)
    print('D hot sill W/A/V',E,R,round(P,4),round(i,4),round(P/i,4))

