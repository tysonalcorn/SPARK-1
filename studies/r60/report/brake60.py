"""Independent S55 fixed-torque window screen. SI forces, coordinates in mm. Pass the brake directory."""
import csv,itertools,sys,math
from pathlib import Path
def table(n):return list(csv.DictReader((Path(sys.argv[1])/(n+'.csv')).open()))
basis=table('basis')[-1]
m,bx0,rad,x0,y0,z,mb,xb,zb=[float(basis[k]) for k in 'kg backX radius x y z beam bx bz'.split()]
print(basis['basis'],m,'kg',rad,'mm')
span=176-bx0
g=9.80665
w=m*g/math.hypot(1,.02)
bounds={(r['mode'],int(r['d']),r['mu'],r['fault']):r for r in table('bound')if r['basis']==basis['basis']}
modes={'stop':(.05,0),'faststop':(.10,0),'park':(0.,0),'door':(0.,22.2)}
faults={'all':(), 'LF':(0,), 'RF':(1,), 'LB':(2,), 'RB':(3,), 'LF_RB':(0,3),'RF_LB':(1,2),'left':(0,2),'right':(1,3),'front':(0,1),'back':(2,3)}
def react(dx,dy,moment,d,mode):
    a,p=modes[mode]
    x,y=x0+dx,y0+dy
    h=d*(w*.02+m*g*a)
    p*=d
    fL=h*(236+y)/472+p*(236-263)/472
    fR=h+p-fL
    left=w*(236+y)/472
    front=(w*(x-bx0)+h*z+p*1000)/span
    lf=((mb/m)*(w*(xb+45)+h*(zb-47))+47*fL+1000*moment-left*(bx0+45))/span
    rf=front-lf
    return (lf,rf,left-lf,w-left-rf),(abs(fL),abs(fR))
combos=list(itertools.product((-24,0,24),(-24,0,24),(-2,0,2)))
# A single torque is bounded from below by the demand at a surviving wheel and
# above by physical incipient sliding on the lightest wheel at the modeled deceleration.
# These are necessary screens for prescribed longitudinal motion, not sufficient control laws.
checks=0
for mode in modes:
    for tag,mu in [('dry',(.6,.6)),('poorL',(.2,.6)),('poorR',(.6,.2)),('both',(.2,.2))]:
        min_adh=float('inf')
        needed=[0.,0.]
        singles=total=0
        for d in (-1,1):
            trials=[react(*q,d,mode)for q in combos]
            for (n,demand)in trials:
                min_adh=min(min_adh,min(v*mu[i%2]*rad/1000 for i,v in enumerate(n)))
                for i in range(2):needed[i]=max(needed[i],demand[i]*1.5*rad/1000)
            for off,skips in faults.items():
                counts=[]
                for cap in (1e6,4,5,8):
                    k=0
                    for n,demand in trials:
                        eligible=[sum(min(n[j]*mu[i],cap*1000/rad)for j in (i,i+2)if j not in skips)for i in (0,1)]
                        k+=min(n)>=5 and all(f>=1.5*t-1e-8 for f,t in zip(eligible,demand))
                    counts.append(k)
                src=bounds[mode,d,tag,off]
                assert counts==[int(src[key])for key in ('feasible','SL09_SLIM','SL10_SLIM','SL12_SLIM')]
                assert abs(min(min(n)for n,_ in trials)-float(src['min_wheel_N']))<2e-6
                if len(skips)==1: singles+=counts[0];total+=len(trials)
                if off in ('left','right'):assert not counts[0]
                checks+=1
        if tag in ('dry','poorR','poorL'):
            print(mode,tag,'single loss with independent modulation',str(singles)+'/'+str(total),'one survivor Nm required L/R',*[round(i,3)for i in needed],'min incipient slide Nm',round(min_adh,3) if min_adh>0 else 'loss of support')
print('independent bound rows',checks,'annular reservations blocked',sum(int(i['hits'])>0 for i in table('fit55')),'/',len(table('fit55')))
print('only an onset screen, assumed 2 percent downhill, net target 0.05g')
# Sensitivity if free roll persists through the total electrical + mechanical latency.
# Solve d = v*t + a*t^2/2 + (v+a*t)^2/(2*b), no traction until full response.
a=.02*w/m
decel=.05*g
for speed in (.06,.30):
    for ms in (0,15,30,50,100,200):
        t=ms/1000
        dist=1000*(speed*t+a*t*t/2+(speed+a*t)**2/(2*decel))
        print(speed,'m/s',ms,'ms',round(dist,3),'mm')
# Allowable latency for illustrative 10 mm reserve beyond instantaneous braking.
for speed in (.06,.30):
    t=(math.sqrt(speed**2+2*a*.010/(1+a/decel))-speed)/a
    print(speed,'m/s 10 mm additional distance budget, max delay ms',round(1000*t,3))

