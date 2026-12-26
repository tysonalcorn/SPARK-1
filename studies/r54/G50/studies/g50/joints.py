# SPDX-License-Identifier: MIT
from core import *
from math import pi
import numpy as np
g=9.80665
def worst(coords,missing,F,e,h,clamp,proof,running=False):
    # XZ plane through shaft, imposed load at (0,e,-h). No friction credit.
    a=np.array([p for i,p in enumerate(coords)if i!=missing],dtype=float)
    B=np.c_[np.ones(len(a)),a];N=B@np.linalg.inv(B.T@B)
    xc,zc=a.mean(axis=0);a-=a.mean(axis=0)
    trials=[]
    for ang in range(0,360,15):
        fx=F*.6*sin(radians(ang));fy=F*.6*cos(radians(ang))
        ty=-h*fx if not running else (100000 if fx<0 else -100000)
        n=np.maximum(0,N@[fy,-e*fx,-e*F-h*fy])
        s=np.array([fx,F])/len(a)+np.c_[a[:,1],-a[:,0]]*(ty+xc*F-zc*fx)/np.sum(a*a)
        v=np.linalg.norm(s,axis=1)
        eq=np.hypot(clamp*1.2+1.5*n,np.sqrt(3)*v)
        j=eq.argmax()
        trials.append(dict(az=ang,x=a[j][0]+xc,z=a[j][1]+zc,pull=n[j],V=v[j],eq=eq[j],margin=proof-eq[j],vmax=v.max()))
    w=max(trials,key=lambda r:r['eq']).copy()
    w['vmax']=max(q['vmax']for q in trials)
    return w

# Apply Fx, Fy and upwards +F at (0, e, -h). Axial bolt group moments:
# sum(x N) = -e Fx, sum(z N) = -(eF+hFy), sign of Mx re-evaluated below.
# Inboard axial demand N follows external Fy, x and z moments.
def loads():
    # Reaction at wheel plane is actually upward +F. Worst sign is enveloped by a second pass.
    lip=data('lip')
    Ws=max(float(t['passive_factor'])*g for t in lip)
    Fs=max(1.5*float(t['mass'])*g*float(t['corner'])for t in lip)
    m6=[];shaft=[];tie=[];pivot=[]
    post=[(-43.5,-47),(43.5,-47),(-40,45),(40,45)]
    for F,off in product([500,Ws,2*110*g*.5,1.5*110*g,2505,3340],[0,20]):
        for name,coords,e,eng in [('hub',[(28*cos(j*pi/3),28*sin(j*pi/3))for j in range(6)],42,8),
                                    ('post',post,54,10),('wall',post,100.8,11.8)]:
            for missing in range(-1,len(coords)):
                a=max([worst(coords,missing,F,e+off,h,5000,11600)for h in (70,-70)],key=lambda w:w['eq'])
                # Shear-only, positive location, no friction credit.
                m6.append(dict(F=F,edge=off,location=name,lost=missing,**a,
                     thread_avg=(6000+1.5*a['pull'])/(.5*pi*4.77*eng),
                     local_bearing=a['vmax']/(10*2) if name!='hub'else a['vmax']/(6*12),
                     ligament=a['vmax']/(2*3.4*2) if name=='post'else '',
                     post_bending=32*a['vmax']*46.8/(pi*(14**3-6**4/14)) if name=='post'else ''))
        for D,e in [(20,30),(26,32),(24,42)]:
            # Conservatively superpose bounding scrub components, end contact and root notch allowance.
            M=F*hypot(e+off+70*.6,(e+off)*.6)
            T=F*70*.6
            W=pi*D**3/32
            nominal=hypot(M/W,math.sqrt(3)*T/(2*W))
            shaft.append(dict(F=F,edge=off,D=D,nominal=nominal,notch2=2*nominal,margin600=600/(2*nominal),
              ring_N=.6*F,cap_avg_MPa=.6*F/20.1,pilot_avg_MPa=F*hypot(1,.6)/24/8))
    # G49 strengthened roller group carried over. No credit for unknown stop stiffness.
    for F in (Ws,Fs,1670,2505,3340,3900,4200,5000):
        for j in range(-1,6):
            t=worst(list(product([-20,0,20],[-17,21])),j,F,119,42,8000,21200)
            tie.append(dict(F=F,lost=j,**t))
    for F in (Ws,Fs,1670,2505):
        for share,nb in product([0,.5,.75,1],[1,2]):
            M=F*118+56845;H=M*share/95;V=hypot(H,F*.6)/nb;T=(M-F*7)*(1-share)*1.5/nb/7
            pivot.append(dict(F=F,share=share,live=nb,M6=hypot(5000+T,math.sqrt(3)*V),M8=hypot(8000+1.5*H/nb,math.sqrt(3)*F/nb)))
    for k,t in [('joint',m6),('spindle',shaft),('tie',tie),('foundation',pivot)]:save(k,t)
    # Fixture only. Open end to first support, unsupported portion, two versus one carrier.
    beam=[];pickup=[];p=8.1*g
    for side,Y in [('D',268),('U',328)]:
        for offset,m,n in product([0,24],[1,1.5,2],[1,2]):
            F=p*m/n
            for L in [279-184,279-(Y+172)/2+offset]:
                I=12*13.5**3/12
                # compare fixed-root hypothesis and two simple pads with a backspan
                span=Y+224-279
                for model in ['clamp','pads']:
                    defl=F*L**2*(L+(0 if model=='clamp'else span))/(3*205000*I)
                    beam.append(dict(side=side,assumption=model,offset=offset,live=n,factor=m,span=L,backspan=span,
                       MPa=F*L*6.75/I,deflection=defl,room_055=.55-defl,room_tight=.041-defl,anchortension=F*L/span))
        for start in range(241):
            for drift in [-24,0,24]:
                y=(172+Y)*.5+drift+start
                # leading backup and fixed bed independent of the two blades.
                # Bed only to Y. Catch pads first support at Y+15. Plan projection only.
                stop=Y if start<15 else Y+start
                low=172+start
                bed=(172+start<Y)
                far=min(Y+290,Y+start)
                first=max(Y+15,low)
                # Include the 15 mm unsupported nose and rear transition onto the receiver.
                lo=low if bed else first;hi=Y if start<=15 else far
                pickup.append(dict(side=side,stroke=start,bias=drift,lo=lo,hi=hi,margin=min(y-lo,hi-y),drop=0.55 if start<=15 else 1.30,
                 mix=int(bed and start>15)))
    save('blade',beam);save('projection',pickup)
    impact=[]
    for Fgap in [.55,1.30,4]:
        for d in [.10,.25,.5,1,2]:
            # linear force rise from zero during stroke d. Actual force time curve unknown.
            peak=2*p*(Fgap+d)/d
            impact.append(dict(free_mm=Fgap,d_mm=d,peak=peak,stop_moment_MPa=peak*7*32/(pi*6.47**3),screw_shear_MPa=peak/36.6,seat_MPa=peak/(6*3)))
    save('stop_shock',impact)
if __name__=='__main__':loads()
