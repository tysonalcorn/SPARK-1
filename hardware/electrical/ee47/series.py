from base import *
from collections import defaultdict
D=read(O/'stages.csv')
T=[];Y=[];Z=[]
def iv(e,r,p):
 m=e-.2
 i=2*p/(m+math.sqrt(m*m-4*r*p))
 return i,m-r*i
for e,r in [(44,.44),(48,.44),(51.2,.44),(48,.54)]:
 for growth,coil in [(3,0),(10,14)]:
    a=defaultdict(list)
    for t in D:
        dur=float(t['s'])/3600
        drive=float(t['D_W'])
        pd=drive+growth+(4*coil/.85 if drive>=85 else 0)
        ia,va=iv(42,.15,float(t['U_W'])+growth)
        ib,vb=iv(e,r,pd)
        a[t['mode'],t['route'],int(t['n']),int(t['j'])].append((dur,ia,ib,va,vb))
    seq=defaultdict(list)
    for (mode,route,n,j),w in a.items():
        hu=sum(t*i for t,i,*_ in w);hd=sum(t*i for t,_,i,*_ in w)
        v=min(z[4]for z in w);aD=max(z[2]for z in w)
        time=sum(z[0]for z in w)*60
        Y.append(dict(demand=mode,route=route,n=n,j=j,growth=growth,extra_wheel_coil=coil,OC=e,R=r,minutes=time,U_H20_Ah=hu,D_Ah=hd,
            min_drive_V=v,D_Amax=aD,least_module_V_if_0p5V_weaker=e/4-.5-.1*aD,
            resistive_Wh=sum(z[0]*z[2]**2*r for z in w),D_margin_9Ah=5.4-hd,D_margin_7Ah=4.2-hd))
        seq[mode,route,n].append((hu,hd,v,aD,time))
    for (mode,route,n),w in seq.items():
        u=max(z[0]for z in w);d=max(z[1]for z in w);v=min(z[2]for z in w);i=max(z[3]for z in w)
        T.append(dict(demand=mode,route=route,n=n,growth=growth,extra_wheel_coil=coil,OC=e,R=r,Umax_Ah=u,Dmax_Ah=d,Dmin_V=v,peak_A=i,
              U_H20_margin=12-u,D_9Ah_margin=5.4-d,D_7Ah_margin=4.2-d,drive_bus_and_A=int(v>=40 and i<=15),
              coupled_energy_only=int(u<=12 and d<=5.4),implied_max_ready_hours_if_uniform=sum(z[4]for z in w)*min(12/sum(z[0]for z in w),5.4/sum(z[1]for z in w))/60,
              single_module_charge_minutes_lower_bound=d/2.25*60))
 for a in (10,12,15):
    bus=e-.2-a*r
    Z.append(dict(OC=e,R=r,A=a,bus=bus,load_W=bus*a,I2R_W=r*a*a,indiv_equal=e/4-.1*a,weak=e/4-.5-.1*a,thermal_module_W=.1*a*a,
        minimum_OC=40+.2+r*a,minimum_OC_for_10V_weak=(10+.5+.1*a)*4))
write('D_energy',Y);write('D_decision',T);write('D_line',Z)
print(len(Y),len(T),len(Z))
