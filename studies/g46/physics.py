# SPDX-License-Identifier: MIT
from core import *
import numpy as np
G=9.80665
def sill():
    rows=[]
    u=np.linspace(-5,130,1351)
    for h,skew,settle,roll in product([3,6.35],[0,5,10,15,20,30],[0,1,2,3,4],[0,1]):
        R=67.5-settle
        rise=np.maximum(0,h+np.sqrt(np.maximum(R**2-np.maximum(u,0)**2,0))-R)
        for lead in [1,0]:
            shift=(236-125.2)
            s=np.maximum(0,u-shift*math.tan(radians(skew)))
            gap=R+rise*lead-np.sqrt(np.maximum(0,57.5**2-s**2))-h-shift*sin(radians(roll))
            gap[s>57.5]=1e5
            i=gap.argmin()
            rows.append(dict(h=h,skew=skew,settle=settle,roll=roll,continuous=lead,gap=gap[i],at_u=u[i],lift=rise[i]*lead,
             wall=14-h-settle-(236-115.2)*sin(radians(roll)),tie_level=15-h-settle,
             engaged=int(gap[i]<0)))
    save('sill',rows)
    rows=[]
    for h,m,frac in product([0,3,6.35],[103,110],[.25,.45,.55,.70]):
        N=m*G*frac;T=1.5*(N*math.sqrt(2*.0675*h/1000-(h/1000)**2)+.055*.0675*m*G/4)
        rows.append(dict(lip=h,kg=m,frac=frac,N=N,request=T,margin=23.6-T,traction_ratio=T/(.0675*N),
          brake_grip_mu35=N*.35*.0675,brake_grip_mu60=N*.60*.0675))
    save('drive',rows)
def joints():
    rows=[]
    # One drive station load, 1.5 shock comparison. Station longitudinal offset to nearest tie ≤78.
    for frac,n,foot,preload,sharing in product([.25,.45,.55,.70],[1,2],[7,10],[0,1],[0,.50,.75,.90,1]):
        F=1.5*110*G*frac
        M=F*118
        H=M*sharing/(149-54)
        T=F*(118-foot)*(1-sharing)*1.5/n/foot
        V=math.hypot(H,.6*F)/n
        m6=hypot(5000*preload+T,math.sqrt(3)*V)
        # include one full wheel load in tie shear as a deliberately adverse alternative path.
        m8=hypot(8000*preload+1.5*H/n,math.sqrt(3)*F/n)
        rows.append(dict(fraction=frac,n=n,toe=foot,preload=preload,sharing=sharing,F=F,H=H,pry=T,transverse=V,
          M6_equiv=m6,M6_88=11600-m6,M6_129=19500-m6,M8_equiv=m8,M8_88=21200-m8,
          joint_slip_mu='' if not preload else V/5000,ntap_req_MPa=(8000*preload+1.5*H/n)/(.5*math.pi*6.65*17),
          pilot_MPa=F/(n*13*3),lip_MPa=F/(n*2*3*2.5),
          weak_axis_MPa=H*78*6/(52*10**2),vertical_MPa=F*78*6/(10*52**2),
          open_cantilever_mm=H*78**3/(3*69000*52*10**3/12),
          short_tie_buckle_N=math.pi**2*69000*50*18**3/12/230.4**2,
          axial_mm=230.4*H/(69000*(50*18-math.pi*4**2*2))))
    save('tie',rows)
def stop():
    rows=[]
    for speed,mu,L,r,k,lag in product([.03,.06],[.35,.60],[.447,.5,.6],[.211,.261],[.18,.26],[.01,.025,.05,.10]):
        a=mu*G*L;alpha=a*r/k**2
        dt=min(lag,speed/(a+r*alpha))
        rows.append(dict(speed=speed,mu=mu,L=L,r=r,k=k,lag=lag,saturation_s=dt,
          v_after=speed-a*dt,omega_deg_s=degrees(alpha*dt),yaw_deg=degrees(alpha*dt*dt/2),
          drift_no_moment_deg=degrees(alpha*dt*(lag-dt)),free_translation_if_no_brake_mm=speed*lag*1000))
    save('brake',rows)
    rows=[]
    # One-sided parking in static equilibrium needs counter-yaw via lateral forces or other stations.
    for m,F,s,h,arm,mu in product([103,110],[0,22.2],[0,.01,.05],[.93,1.219],[.265,.345],[.35,.60]):
        need=1.5*(m*G*s+F)
        yaw=1.5*((.236+.025)*m*G*s+(.236+arm)*F)
        rows.append(dict(m=m,F=F,grade=s,h=h,arm=arm,mu=mu,req=need,yaw=yaw,each_lateral=yaw/.378,
         grip_min_pair=mu*.447*m*G,torque_tread=need*.0675,
         tip_moment_Nm=1.5*F*h,fully_supported_restoring_Nm=m*G*(.153-.355*s),
         after_loss_shift_mm=1.5*F*h*1000/m/G))
    save('park',rows)
def energy():
    profiles={}
    for r in e('legs'):profiles.setdefault((r['profile'],r['route'],int(r['legs'])),[]).append(r)
    rows=[]
    for (p,route,n),v in profiles.items():
        for watts in [0,5,10]:
            u=[float(r['upper_Wh']) for r in v]
            d=[float(r['drive_Wh'])+4*watts*float(r['minutes'])/60 for r in v]
            rows.append(dict(profile=p,task=route,legs=n,per_motor_extra_W=watts,
             min=sum(float(r['minutes'])for r in v),upper=sum(u),drive=sum(d),
             upper_max=max(u),drive_max=max(d),U624=624-max(u),D624=624-max(d),
             U540=540.8-max(u),D540=540.8-max(d),Umin=min(float(r['Umin'])for r in v),Dmin_before_extra=min(float(r['Dmin'])for r in v)))
    save('energy',rows)
if __name__=='__main__':sill();joints();stop();energy()
