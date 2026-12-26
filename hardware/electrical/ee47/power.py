"""No operational code. Reproduce the EE46A/L24 trace before evaluating independent channels."""
from base import *
from collections import defaultdict
d=read(I/'ledger.csv')
phase={(q['profile'],q['phase'],q['yaw']):q for q in read(I/'phase.csv')}

def am(p,mode):
 if mode=='stress':return max(p+9,p/.82)
 curve=[.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365]
 if p<46.08:return p+46.08*(1/.875-1)
 a=min(10,p/46.08);b=min(9,int(a));return p/(curve[b-1]+(a-b)*(curve[b]-curve[b-1]))

def point(p,e,r):
 a=e-.2;assert a*a>4*p*r
 i=2*p/(a+math.sqrt(a*a-4*p*r));return i,a-r*i
agg=defaultdict(list);stages=[]
for r in d:
    mode=r['profile'].split('-')[0];key=(mode,r['route'],int(r['legs']),int(r['leg']))
    q=phase[mode,r['stage'],r['yaw']]
    on=int(r['yaw']);h=float(r['s'])/3600
    ke,ohm,eta=(.2421,.9140945,.85)if mode=='stress'else(.269,.67969,.87)
    yaw=(1.5*ohm*(1.65/ke)**2+1.65*math.pi/6)/eta if on else 0
    p=float(r['upper_W'])-float(q['AM_in'])+am(2+float(q['arm_W'])+yaw,mode)+14*on/.8
    drive=float(r['drive_W'])
    agg[key].append((h,p,drive))
    stages.append(dict(mode=mode,route=r['route'],n=key[2],j=key[3],stage=r['stage'],s=h*3600,yaw_W=yaw,coil_W=on*14,U_W=p,D_W=drive))
for r in read(I/'energy.csv'):
    k=(r['profile'].split('-')[0],r['route'],int(r['legs']),int(r['leg']))
    assert abs(sum(point(p,42,.15)[0]*42*h for h,p,w in agg[k])-float(r['upper_Wh']))<.001
write('stages',stages)
# Evaluation points are coupled assumptions, not measured SOC curves.
legs=[];summary=[];peak=[];upper=[]
for c in 'ABC':
 split=c=='C';gc=c=='B'
 for uoc,ur,go,gr in [(42,.15,47,.05),(45,.10,49,.04),(48,.04,51.2,.02)]:
    de,dr=(go,gr)if gc else (uoc,ur)
    for growth,brake in [(3,0),(10,0),(10,14)]:
        schedules=defaultdict(dict)
        for (mode,route,n,j),parts in agg.items():
            hours=ah=dh=uu=du=up=dp=0
            uv=dv=100
            for h,p,w in parts:
                # brake is incremental continuous release sensitivity during assumed movement. fixed allowance PER island
                pu=p+growth
                pd=(w+(4*brake/.85 if w>=85 else 0))*(.65 if split else 1)+growth
                ia,v=point(pu,uoc,ur);ib,t=point(pd,de,dr)
                hours+=h;ah+=ia*h;dh+=ib*h;uv=min(uv,v);dv=min(dv,t);up=max(up,ia);dp=max(dp,ib)
                uu+=h*ia*ia*ur;du+=h*ib*ib*dr
            id=dict(case=c,mode=mode,route=route,n=n,Uoc=uoc,Doc=de,growth=growth,extra_coil=brake)
            legs.append(id|dict(j=j,minutes=hours*60,U_Ah=ah,D_Ah=dh,U_Wh=ah*uoc,D_Wh=dh*de,Upeak_A=up,Dpeak_A=dp,Umin_V=uv,Dmin_V=dv,U_I2R_Wh=uu,D_I2R_Wh=du))
            schedules[mode,route,n][j]=(id,hours*60,ah,dh,uv,dv)
        for (mode,route,n),rows in schedules.items():
            seq=[rows[j]for j in range(1,n+1)]
            id=seq[0][0];a=max(z[2]for z in seq);b=max(z[3]for z in seq)
            time=sum(z[1]for z in seq);station=30 if n>1 else 0
            # Synchronized offboard recharging of previous set with a dedicated charger per battery.
            cmin=[max(z[2]/3.75,z[3]/(8 if gc else 3.75))*60+30 for z in seq[:-1]]
            wait=sum(max(0,prev-z[1])for prev,z in zip(cmin,seq[1:-1]))
            summary.append(id|dict(powered_min=time,Umax_Ah=a,Dmax_Ah=b,U_Ah_after_reserve=18-a,D_Ah_after_reserve=18-b,
             margin65_Ah=15.6-max(a,b),Umin_V=min(z[4]for z in seq),Dmin_V=min(z[5]for z in seq),
             both_energy_only=int(max(a,b)<=18),critical_island='U'if a>=b else'D',precharged_min=time+station*(n-1),
             two_sets_min=time+station*(n-1)+wait,one_set_min=time+station*(n-1)+sum(cmin),
             future_dock_min=time+12*(n-1)+sum(cmin)))
 for e in ([44.8,47,49,51.2,57] if gc else [39,42,45,48,54.6]):
    for r in ([.02,.05,.10]if gc else[.04,.10,.15]):
        for efficiency in (.85,.72):
            for aux in (50,150):
                n=2 if split else 4
                p=(n*700/efficiency+aux*n/4)
                cap=100 if gc else 40;low=44.8 if gc else 40
                tgt=max(low,p/cap)
                vreq=tgt+.2+r*p/tgt
                if (e-.2)**2<4*p*r:i=v=loss='no equilibrium';ok=0
                else:
                    i,v=point(p,e,r);loss=r*i*i
                    ok=int(i<=cap and v>=low and (gc or p<=2000))
                peak.append(dict(case=c,oc=e,R=r,eta=efficiency,total_aux=aux,per_source_W=p,line_A=i,bus_V=v,combined_I2R_W=loss,
                  screen_A=cap,required_open_V=vreq,recommended_A=45 if gc else 40,VI_only=ok))
for tag,motor,yaw in [('warm',180,45.0836531),('stress',240,75.9439833)]:
 for oc in (39,42,45,48,54.6):
    for r in [.04,.10,.15]:
        for coil in (14,16.8):
            v=oc-.2
            for _ in range(100):
                pa=(motor+2+yaw)/.82/(v-.14);ph=(129.94871795+coil)/.81/(v-.14);pb=54/.8/(v-.13)
                total=pa+ph+pb+13/v+.015
                v=oc-.2-r*total
            t=40.14
            threshold=t+.2+r*((motor+2+yaw)/.82/(t-.14)+(129.94871795+coil)/.81/(t-.14)+54/.8/(t-.13)+13/t+.015)
            upper.append(dict(load=tag,arm=motor,coil=coil,OC=oc,R=r,weak_V=v-.14,required_OC=threshold,A=total,AM_A=pa,HC_A=ph,B5_A=pb,
              resistive_W=total*total*r,HC_out_margin_W=151.2*.98-129.94871795-coil,EE46_hot_AM_margin_A=9-pa,hot_HC_margin_A=5.1-ph))
write('legs',legs);write('mission',summary);write('drive',peak);write('upper',upper)
print('L24 exact stages and checks',len(stages),len(agg),len(legs),len(summary),len(peak),len(upper))
