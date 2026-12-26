"""Apply actual 14 W nominal release to L24 working results and re-evaluate all capacities."""
import sys,csv,math,zipfile
from collections import defaultdict
from pathlib import Path
o=Path(sys.argv[1]);S=Path(__file__).resolve().parent/'snapshot'
def ref(name):return list(csv.DictReader((S/(name+'.csv')).open()))
def read(z,k):return list(csv.DictReader(z.read(k+'.csv').decode().splitlines()))
def write(n,a):
 with (o/(n+'.csv')).open('w',newline='')as f:
    w=csv.DictWriter(f,list(a[0])+['release'],lineterminator='\n');w.writeheader()
    for r in a:w.writerow({k:round(v,7)if isinstance(v,float)else v for k,v in r.items()}|{'release':0})
s=zipfile.ZipFile(sys.argv[3]);e=zipfile.ZipFile(sys.argv[4])
d=read(e,'hardware/electrical/ee46/tables/ledger')
d=[r for r in d if r['profile'].endswith('-future')]
phase={(q['profile'],q['phase'],q['yaw']):q for q in read(s,'snap/phase')if q['hold']=='future'and q['separate']=='0'}
def am(p,mode):
 if mode=='stress':return max(p+9,p/.82)
 curve=[.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365]
 if p<46.08:return p+46.08*(1/.875-1)
 a=min(10,p/46.08);b=min(9,int(a));return p/(curve[b-1]+(a-b)*(curve[b]-curve[b-1]))
def I(p,oc):return 2*p/(oc-.2+math.sqrt((oc-.2)**2-.6*p))
a=[];b=[];c=[];checks={}
for r in ref('energy'):
 if r['proposal']=='spring_full'and r['profile'].endswith('-future'):
    checks[(r['profile'].split('-')[0],r['route'],int(r['legs']),int(r['leg']))]=float(r['upper_Wh'])
for oc in (42,48,52):
 for A in (3,10):
    agg=defaultdict(lambda:[0]*6)
    for r in d:
        mode=r['profile'].split('-')[0];key=(mode,r['route'],int(r['legs']),int(r['leg']))
        q=phase[mode,r['stage'],r['yaw']]
        on=int(r['yaw']);h=float(r['s'])/3600
        ke,ohm,eta=(.2421,.9140945,.85)if mode=='stress'else(.269,.67969,.87)
        torque=1.65
        yaw=(1.5*ohm*(torque/ke)**2+torque*math.pi/6)/eta if on else 0
        p=float(r['upper_W'])-float(q['AM_in'])+am(2+float(q['arm_W'])+yaw,mode)+14*on/.8
        U,D=I(p+A,oc),I(float(r['drive_W'])+A,oc)
        z=agg[key];z[0]+=h;z[1]+=h*U;z[2]+=h*D;z[3]+=h*I(p,42)*42;z[4]+=h*on;z[5]=max(z[5],U)
    assert len(agg)==len(checks)==46 and all(abs(v[3]-checks[k])<.001 for k,v in agg.items())
    groups=defaultdict(list)
    for (mode,route,n,j),(h,U,D,refWh,y,mx)in agg.items():
        a.append(dict(mode=mode,route=route,n=n,j=j,OC=oc,growth=A,h=h,release_Wh=y*14,full_Wh_42_before_growth=refWh,
         upper_Ah=U,drive_Ah=D,sourceU_Wh=oc*U,sourceD_Wh=oc*D,Umargin_Ah=12-U,Dmargin_Ah=12-D,phase_peak_U=mx))
        groups[mode,route,n].append((j,h*60,U,D))
    for (mode,route,n),seq in groups.items():
        seq.sort()
        for rate in (3.75,5.):
            cmin=[max(u,d)*60/rate+30 for j,minutes,u,d in seq[:-1]]
            wait=sum(max(0,t-q[1])for t,q in zip(cmin,seq[1:-1]))
            power=sum(q[1]for q in seq);M=max(max(q[2:])for q in seq)
            b.append(dict(mode=mode,route=route,n=n,oc=oc,growth=A,bulk_A=rate,max_Ah=M,margin=12-M,margin65=10.4-M,
              powered_min=power,incremental_wait=wait,precharged_min=power+20*(n-1),recycle_min=power+20*(n-1)+wait,
              recharge_min=power+20*(n-1)+sum(cmin),dock_min=power+12*(n-1)+sum(cmin)))
for tag,motor,yaw in [('warm',180,45.0836531),('stress',240,75.9439833)]:
 for oc in (42,44,48,52,58.8):
    for coil in (14,16.8):
        p=(129.94871795+coil)/.81
        v=oc-.2
        for _ in range(100):
            pa=(motor+2+yaw)/.82/(v-.14);ph=p/(v-.14);pb=54/.8/(v-.13)
            total=pa+ph+pb+13/v+.015
            v=oc-.2-.15*total
        c.append(dict(load=tag,arm=motor,nominal_or_growth_coil_W=coil,ocv=oc,common=v,weak=v-.14,total=total,AM=pa,HC=ph,B5=pb,
          HC_out_margin_at98=151.2*.98-129.94871795-coil,HC_40C_margin=6-ph,HC_50C_margin=5.1-ph,AM_40C_margin=9-pa))
write('g46_energy',a);write('g46_continuation',b);write('g46_peak',c)
print('verified 46 L24 data points plus 14 W full coil cases',len(a),len(b),len(c))
