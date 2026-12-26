"""EE41 new scenario arithmetic. Prior summary values are checks, not recovered files."""
from pathlib import Path
import sys,math,csv
from itertools import product
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
def rows(name,head,items):
    with (out/(name+'.csv')).open('w',newline='')as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(head.split()+['release'])
        for r in items:
            assert len(r)==len(head.split()),(r,head)
            w.writerow([round(t,7)if isinstance(t,float)else t for t in r]+[0])
packs={'N40':(1920,11.1,20,839.99),'N50':(2400,13.8,25,889.99),'N60':(2880,16.6,30,1239.99)}
def source(w,r,V=42):
    assert 4*w*r<V*V
    i=2*w/(V+math.sqrt(V*V-4*w*r))
    return i,V-i*r,i*V
def leg(name,profile,R=.35,extra=10,n=24,rev=6,rides=3,wait=1,last=1,second=0,structure=0,mult=1):
    # Legacy phase allowances are intentionally preserved to compare energy only.
    # No new mobility part is assigned these demands.
    high=profile=='high'
    busy=profile in ['high','combined']
    m=110+packs[name][1]-11.1+structure
    f=.9;off=.080;r=.070;h=.00635
    W=m*9.80665;N=W*(f+off/.238)/2
    a=math.sqrt(h*(2*r-h))
    t1=1.5*(N*a+.055*W*r);t2=1.5*(f*W-N)*a
    k=.167*7360/247*.85
    lip=(t1+t2)*.06/(r-h)/.765+(.40 if high else .20)*3*((t1/k)**2+(t2/k)**2)+20
    dc={'lip':lip,'roll':85*m/64.33761744 if high else 30*m/100.3837493,
        'turn':150 if high else 80*m/100.3837493}
    u=(132.722353 if high else 71.131765)
    brake=34+(57.85 if high else 55)
    srv=(u+brake)/.9+12
    w={'wait':u/.90,'boot':150,'arm':(u+14)/.90+117.888589,'scan':(u+20)/.90,
        'resume':220 if busy else 150,'close':60,'export':60}
    k=2*(n+rev);s=2*rides;more=2*rides if busy else 0;slow=30 if busy else 10
    frac=1 if high else .4;path=4726.852/60;cross=730/60
    flow=(848*480*4*15+2*5000*16+20000)*1.15
    segments=[('start',180,'boot'),('localize',300+120*second,'wait'),
         ('staging corridor',480 if n<24 else 0,'roll'),
         ('interroom',60*n,'roll'),('door contact',30*k,'arm'),('door wait',5*k+more*20,'wait'),
         ('door path',(path-2)*k,'roll'),('door sill',2*k,'lip'),('pivot',18*k,'turn'),
         ('moving scan',n*150*frac,'roll'),('stationary scan',n*150*(1-frac),'scan'),
         ('quality check',n*60,'wait'),('car approach',s*(60-cross),'roll'),
         ('car path',s*(cross-2),'roll'),('car sill',s*2,'lip'),('button',s*20,'arm'),
         ('ride and wait',rides*(360+(300 if more else 0)),'wait'),
         ('moving revisit',rev*180*frac,'roll'),('stationary revisit',rev*180*(1-frac),'scan'),
         ('restart',(k+s+n+rev+rides+2*more+2*(n<24))*slow,'resume'),
         ('hold',1800*wait,'wait'),('extra contact',more*30,'arm'),('yield',more*60,'wait'),
         ('detour',more*30,'roll'),('retreat',480,'roll'),('review',300,'wait'),
         ('authorized export',flow*(24*210+6*180)/60e6*last,'export'),('isolate',120,'close')]
    result=[]
    for label,t,q in segments:
        moving=q in dc
        motor=dc[q]*mult if moving else 0
        bus=(srv+motor if moving else w[q])+extra
        loss=(motor+12)/37 if moving else 0
        i,v,p=source(bus+loss,R)
        # Separately powered base comparison. Remove only mobile traction and brake
        # allowances. Retain every restart, all onboard loads and resistance losses.
        payload=(u/.90+extra if moving else bus)
        ia,va,pa=source(payload,R)
        result.append([label,t,q,bus,loss,i,v,i*i*R,p*t/3600,payload,pa*t/3600,va])
    return result
def stats(q):
    valid=[t for t in q if t[1]>0]
    return [sum(t[1]for t in q)/60,sum(t[8]for t in q),min(t[6]for t in valid),
            min(t[6]for t in valid if t[2]in ('roll','lip','turn'))-1,
            max(t[5]for t in valid),sum(t[7]*t[1]/3600 for t in q),max(t[7]for t in valid),
            sum(t[10]for t in q),min(t[11]for t in valid)]
assert abs(stats(leg('N40','combined'))[1]-1398.0108215)<.0001
assert abs(stats(leg('N40','high'))[1]-2441.2609733)<.0001
A=[];H=[];S=[]
for name,profile,R,extra,structure,mult in product(packs,('delayed','combined','high'),(.15,.35),(10,20),(0,3),(1,1.25)):
    settings=[name,profile,110+packs[name][1]-11.1+structure,structure,R,extra,mult]
    phases=leg(name,profile,R,extra,structure=structure,mult=mult)
    v=stats(phases);wh=packs[name][0]
    H.append(settings+v+[wh*.60-v[1],wh*.56-v[1],wh*.52-v[1],wh*.6-v[7],v[1]/.6,int(v[2]>=40 and v[3]>=40 and v[4]<=18.8)])
    if extra==10 and not structure and mult==1 and R==.35:
        A.extend([[name,profile,*t]for t in phases]);print(name,profile,*[round(x,2)for x in v],round(wh*.6-v[1],2))
rows('events','pack profile phase seconds state bus_W reverse_allow_W A preblock_V path_heat_W chemical_Wh independent_payload_W payload_Wh payload_V',A)
rows('sorties','pack profile kg allowance_kg ohm overhead_W traction_scale minutes Wh bus_min_V drive_min_V max_A path_heat_Wh max_path_heat_W independent_payload_Wh payload_min_V margin75 margin70 margin65 independent_margin75 required75_Wh coincidence_screen',H)
for name,profile,rev,late in product(packs,['combined','high'],range(7),(0,1)):
    a,b=[stats(leg(name,profile,n=12,rev=rev if not j else 6-rev,rides=2,wait=late if not j else 1-late,last=j,second=j))for j in range(2)]
    cap=.60*packs[name][0]
    S.append([name,profile,rev,late,a[1],b[1],a[0]+b[0],a[1]+b[1],cap-max(a[1],b[1]),a[1]/546,(a[0]+b[0])/60+a[1]/546+.5])
rows('fallback','pack profile revisit_first wait_first Wh1 Wh2 minutes total_Wh least_margin75 ideal_between_h elapsed_plus_half_hour_h',S)
print('two N40',min(t[8]for t in S if t[:2]==['N40','combined']))
