from base import *
from collections import defaultdict
def table(n):return read(O/(n+'.csv'))
phase={(r['profile'],r['phase'],int(r['yaw'])):float(r['arm_W']) for r in read(P/'phase.csv')}
assert hashlib.sha256((P/'phase.csv').read_bytes()).hexdigest()=='f7e23f2c74ca9d47084c4b2597f606c32440a25123f4160d6b050ebece38bf86'
def am(p,mode):
 if mode=='stress':return max(p+9,p/.82)
 curve=[.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365]
 if p<46.08:return p+46.08*(1/.875-1)
 a=min(10,p/46.08);b=min(9,int(a));return p/(curve[b-1]+(a-b)*(curve[b]-curve[b-1]))

def point(p,e,r):
 a=e-.2;assert a*a>4*p*r
 i=2*p/(a+math.sqrt(a*a-4*p*r));return i,a-r*i

def rowkey(q):
 return q['mode'],q['route'],int(q['n']),int(q['j'])
jobs=defaultdict(list)
for q in rows('stages'):jobs[rowkey(q)].append(q)
for m in ['warm','stress']:
 s=jobs[m,'late',3,3];desk={'review','authorized export'}
 for j in range(1,4):
    t=jobs[m,'late',3,j]
    jobs[m,'desk',4,j]=[q for q in t if q['stage']not in desk|{'isolate'}]+[q for q in t if q['stage']=='isolate']
 jobs[m,'desk',4,4]=[q for name in ['start','review','authorized export','isolate']for q in s if q['stage']==name]
arm=[];limits=[];slack=[];transfer=[]
for desc,rest,spin in [('s1',3,25),('s2',6,50),('s3',10,95),('current_scale',10,196.8)]:
 for split in [0,1]:
    for key,seq in jobs.items():
        m,mission,n,j=key
        if mission=='survey'and n not in (1,3):continue
        ah=peak=aux=0;v0=100
        for q in seq:
            yaw=float(q['yaw_W']);h=float(q['s'])/3600;a=phase[m,q['stage'],int(yaw>0)]
            remain=float(q['U_W'])+10-am(a+2+yaw,m)-float(q['coil_W'])/.8
            unit=spin if yaw else rest
            current=am(a+2+unit,m) if not split else am(a+2,m)+max(unit+9,unit/.82)
            i,v=point(remain+current,46,.15)
            v0=min(v0,v);ah+=i*h;peak=max(peak,i);aux=max(aux,current/(v-.14))
        arm.append(dict(case=desc,split=split,mode=m,route=mission,n=n,j=j,upper_Ah=ah,pack_maxA=peak,AM_combined_maxA=aux,min_V=v0,marginAh=18-ah))
    for oc in [42,45,46,48,54.6]:
        v=oc-.2
        for _ in range(50):
            pa=(242 if split else 242+spin)/.82/(v-.14)
            ps=spin/.82/(v-.14)if split else 0
            total=pa+ps+129.94871795/.81/(v-.14)+54/.8/(v-.13)+13/v+.015
            v=oc-.2-.15*total
        limits.append(dict(case=desc,split=split,OC=oc,V=v-.14,input_A=total,arm_A=pa,yaw_A=ps,arm_hot_margin_A=9-pa,
           compare_yaw_to_7p2_typ_only=7.2-ps if split else '',margin_output_W=460.8-(242 if split else 242+spin)))
write('L25',arm);write('head_limit',limits)
# Thermal accounting assumes a 2m loop, room resistance 3.28 milliohm per metre, 22% uplift.
for v in [54.6,58.8]:
 for amp in [15,22.5,30,45,50]:
    r=2*.00328*1.22
    for m in [.0003,.0015,.005]:
        slack.append(dict(OC=v,I=amp,R_loop=r,R_contact=m,loss_copper=amp**2*r,loss_pair=2*m*amp**2,
           drop=amp*(r+2*m),max_path_for_40=(v-40.2)/amp,over22p5=int(amp>22.5)))
for oc in [54.6,58.8]:
 for cap in [.002,.01,.05]:
    for rock in [.01,.05,.1]:
        e=oc**2*cap/2
        r=oc/2
        transfer.append(dict(OC=oc,F=cap,unlimited_R=rock,raw_I=oc/rock,J=e,R_comparison_for_2A=r,initial_W=oc**2/r,seconds99pct=4.60517*r*cap,
          to_5V_in_5s_ohm=5/cap/math.log(oc/5),allow_to62p4_J=cap*(62.4**2-oc**2)/2,
          allow_to80_J=cap*(80**2-oc**2)/2))
write('harness',slack);write('limits',transfer)
a=table('vehicle')[0];x,y,z0=[float(a[t])for t in 'xyz'];m=float(a['kg'])
for dc in [0,1.19]:
 for mass in [0,.5,1.5]:
    b=m-1.40040451424+.350+dc+mass
    print('L25 inc yaw upgrade kg',round(b,3),'Z',round((m*z0-1.40040451424*915.14885+.35*930+dc*400+mass*400)/b,2))
for q in arm:
 if q['route']=='mixed4'and q['mode']=='stress':print(q['case'],q['split'],round(q['upper_Ah'],3))
print('ok')
