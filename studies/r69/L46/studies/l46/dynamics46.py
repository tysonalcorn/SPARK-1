"""L46 isolated analytic sensitivity model. Does not control hardware."""
import csv
from math import *
def save(name,rows):
 with open(name+'.csv','w')as f:
    w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
# Exact rectangular-interval solution. T in N m. Cut and delay in ms.
def integrate(J,rpm,assist,pulse,duration,drive,cut,lag,B):
 w=rpm*pi/30;x=h=0;peak=w
 te=duration*.001;tc=cut*.001 if cut>=0 else 10;t0=lag*.001
 knots=sorted({0,t0,te,tc,10.})
 for a,b in zip(knots,knots[1:]):
    brake=B if a>=t0 else 0
    acc=(assist+drive*(a<tc)+pulse*(a<te)-brake)/J
    stop=acc<0 and w+acc*(b-a)<=0
    dt=-w/acc if stop else b-a
    d=w*dt+.5*acc*dt*dt;x+=d;h+=d*brake;w+=dt*acc;peak=max(peak,w)
    if stop:
        t=a+dt
        # Independent impulse and first-moment closure
        spans=[(assist,t),(pulse,min(t,te)),(drive,min(t,tc)),(-B,max(0,t-t0))]
        assert abs(J*rpm*pi/30+sum(F*s for F,s in spans))<1e-7
        assert abs(x-rpm*pi/30*t-(sum(F*s*(t-.5*s)for F,s in spans[:3])-B*.5*max(0,t-t0)**2)/J)<1e-7
        return (1+degrees(x),t*1000,h,peak*30/pi,.5*J*peak**2)
 return (None,)*5
I=[.028,.03749725+.000009215,.052]
imp=.06*4.085235735*12.504
def lag(rpm):return 16+60000/(16384*rpm)+15+33
def band():
 rows=[]
 for D in [.12,.18,.24,.26,.30,.36,.94,2.68]:
    for cut in [-1,10,20]:
     for extra in [0,5,10,20]:
        limits=[];best=(inf,None)
        for j in range(1,601):
            r=j/100
            a=[integrate(J,r,.21,imp/3,3,D,cut,lag(r)+extra,.882)[0]for J in I]
            if None in a:continue
            v=max(a);best=min(best,(v,r))
            if v<=10:limits.append(r)
        rows.append(dict(Nm=D,cut_ms=cut,late=extra,min_rpm=min(limits,default=''),max_rpm=max(limits,default=''),points=len(limits),best_rpm=best[1],minimax_deg=best[0]if best[1]else '',release=0))
 save('band46',rows)
def fault():
 A=[]
 for event,ext,m,t in [('nominal',.02,0,0),('off3',.21,imp/3,3),('push',.02,2.4,100),('trap',2.42,0,0),('high',4.95,0,0),('low',.21,0,0)]:
  for J in I:
   for r in [.5,.82,1,1.44,5.4]:
    for brake,path,cut,extra in [(.882,'stuck',-1,0),(.882,'late',-1,5),(.882,'later',-1,10),(.882,'A',10,0),(.882,'B',20,0),(.882,'power',0,0),(.882,'supply50',50,0),(0,'shaft',0,0),(.882,'ideal',20,0),(.882,'fast',10,0)]:
     for D in ([0] if cut==0 else [.24,.26,.3,.36,.94,1.96133,2.68]):
        T=(37 if path=='ideal' else 33 if path=='power' else 43 if path=='fast'else 83 if path=='supply50' else lag(r)+extra)
        x,tm,h,peak,e=integrate(J,r,ext,m,t,D,cut,T,brake)
        reserve=brake-ext-D*(cut<0)
        A.append(dict(event=event,J=J,rpm=r,path=path,D=D,ext=ext,pulse=m,width_ms=t,cut=cut,delay=T,B=brake,total_deg=x,stop_ms=tm,heat_J=h,peak_rpm=peak,peak_J=e,margin=reserve,within=int(x!=None and x<=10 and reserve>0),release=0))
 save('fault46',A)
def power():
 R=.418;K=.13;L=.0006227
 A=[];B=[]
 for T in [.12,.18,.21,.24,.26,.30,.36,.94,2.68]:
    I=T/K
    for V in [12,24,26.4,36]:
        t=-L/R*log(1-I*R/V)
        p=(T/.2011)**2
        b=max(0,(V/I-.75*R)/1.5)
        B.append(dict(V=V,T=T,A=I,reach_us=t*1e6,copper=p,per_leg_R=b,ballast_at_024=1.5*b*(.24/K)**2,release=0))
    for typ,mon in [('integrated',.00),('separate',6.16),('extra',8.16)]:
     for mode,br,enable in [('idle',0,0),('recharge',11,0),('pickup_direct',42.6/.85,0),('yaw',6.637/.85/.88,1),('yaw_charge',11,1)]:
        fixed=10+.72/.85+.1+mon/.85
        run=((T/.2011)**2+1.5*I**2*.05+T*pi/30)/.82
        total=fixed+br+enable*run
        A.append(dict(T=T,mode=mode,label=typ,base=fixed,brake=br,run=enable*run,total=total,margin=25-total,release=0))
 save('budget46',A);save('short46',B)
def lock():
 A=[]
 for mode,T in [('transport',4.085235735*.012504*2*9.80665),('off3',imp/3+.21),('trap',2.42),('severe',4.95),('snag',24),('drive',2.68),('combined',4.95+2.68)]:
    for d in [3.14,4]:
        for F in [0,3647,5499]:
            s=hypot(F,T/.0945);b=32*s*6/(pi*d**3);tau=4*s/(pi*d**2)
            A.append(dict(label=mode,Nm=T,diameter=d,concurrent_N=F,one_pin_N=s,bend_MPa=b,shear_MPa=tau,VM_MPa=hypot(b,sqrt(3)*tau),wall_MPa=s/(2*4*.95),release=0))
 save('transport46',A)
if __name__=='__main__':band();fault();power();lock()
