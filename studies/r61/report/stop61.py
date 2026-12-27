"""S56 shaft brake audit. Static allocation and imposed simultaneous engagement differ."""
from math import hypot,pi
from pathlib import Path
from collections import Counter
import sys,csv
def rows(k):return list(csv.DictReader((Path(sys.argv[1])/(k+'.csv')).open()))
m,b,g=111.8931701,12.4764079,9.80665
normal=g/hypot(1,.02)
W=m*normal
dy=236
pads=['LF','RF','LB','RB']
def rearm(r):
    x=9.6360258+float(r['dx'])
    y=-22.0971507+float(r['dy'])
    d=int(r['d'])
    u,v={'high':(.6,.6),'lowL':(.2,.6),'lowR':(.6,.2),'low':(.2,.2)}[r['mu']]
    motor=[int(k not in r['lost'].split('_')) for k in pads]
    mu=[u,v,u,v]
    l=W*(dy+y)/(2*dy)
    def load(F,lf,door=0):
        fore=(W*(x+198)+F*337.1276801+door*1000)/374
        fl=(153*l+b*normal*(45-11.9132646)+1000*float(r['bias'])+F*b/m*(72.032729-47)+47*lf)/374
        return fl,fore-fl,l-fl,W-l-fore+fl
    return y,d,mu,motor,load
def near(a,b):assert abs(float(a)-float(b))<1.e-5,(a,b)
A=rows('authority')
S=rows('snap')
assert len(A)==2592 and len(S)==864
q=Counter()
req={}
for r in A:
    y,d,mu,motor,load=rearm(r)
    F=d*(.02*W+(.05*m*g if r['mode']=='stop'else 0))
    P=22.2*d if r['mode']=='door'else 0
    lf=((y+dy)*F+(dy-263)*P)/(2*dy)
    rf=F+P-lf
    n=load(F,lf,P)
    near(min(n),r['least_N']);near(max(n),r['max_N']);near(lf,r['left_N']);near(rf,r['right_N'])
    if r['mode']!='stop':continue
    live=[motor[i]*mu[i]*n[i] for i in range(4)]
    for key,T in [('cap4',4),('cap3p8',3.8),('cap3p6',3.6),('cap3p2',3.2)]:
        ok=all(sum(min(T/.075,live[j]) for j in (i,i+2))>=1.5*abs(need) for i,need in enumerate((lf,rf)))
        assert int(ok)==int(r[key])
        q[r['lost'],key]+=ok
    req[r['lost']]=max(req.get(r['lost'],0),abs(rf)*1.5)
# Iterate the force map as a separate check on the active-set solution.
rmax={}
npass=Counter()
for r in S:
    y,d,mu,motor,load=rearm(r)
    force=[0.]*4
    for _ in range(200):
        n=load(sum(force),force[0]+force[2])
        new=[d*live*min(4/.075,u*max(0,N)) for live,u,N in zip(motor,mu,n)]
        if max(abs(x-y) for x,y in zip(new,force))<1.e-9:break
        force=new
    else:raise AssertionError(r)
    eq=min(n)>=5
    assert int(eq)==int(r['equilibrium'])
    if eq:
        yaw=sum((Y-y)*F for Y,F in zip([dy,-dy,dy,-dy],force))/1000
        near(yaw,r['yaw_Nm']);near(min(n),r['least_N'])
        n=r['lost']
        rmax[n]=max(rmax.get(n,0),abs(yaw))
        npass[n]+=1
for name in req:
    print(name,'/216 controllable 4,3.8,3.6,3.2 Nm',*[q[name,k]for k in ('cap4','cap3p8','cap3p6','cap3p2')], 'passive retained, max abs yaw Nm',npass[name],round(rmax[name],4))
for dia in (150,180,200):
    print('D',dia,'mm speed at 60mm/s rpm, necessary 1 live right wheel Nm, 2 share equally',round(3600/pi/dia,3),round(req['RF']*dia/2000,4),round(req['RF']*dia/4000,4))
print('catalog release W x4 and three-hour Wh if always released',4*12.4,round(12*12.4,1))
print('gross shaft C0 limit at 1.5 factor N',round(6550/(1.5*(1+36/44)),2))
# Independent D200 challenge. The source's equal impulse uses normals at the requested
# deceleration, and does not reverse the reported yaw for a change in heading.
# Re-solve force-coupled pitch at incipient fixed torque independently for both headings.
D=rows('../out/stopping')
z=336.93766521483207
stat=Counter(); mt={};yaw0={};corr={};change={};mins={}
for r in D:
    kg=float(r['kg']);y=-21.457354259660576+float(r['dy']);x=9.43012533249588+float(r['dx'])
    d=int(r['heading']);weight=kg*normal
    if r['task']!='stop':continue
    live=[int(k not in r['brake_out'].split('+'))for k in pads]
    l=.5+y/426
    u=.2 if r['grip']=='left' else .6
    v=.2 if r['grip']=='right' else .6
    pair=(round(kg,3),r['brake_out'])
    def traction(F):
        f=.5+(x+F*z/weight)/332
        loads=[weight*i*j for i in (f,1-f)for j in (l,1-l)]
        available=[min(40,n*coef)*ok for n,coef,ok in zip(loads,(u,v,u,v),live)]
        left=sum(available[::2]);right=sum(available[1::2])
        return left+right,(left*(213-y)-right*(213+y))*.001,min(loads),left,right
    goal=d*(.02*weight+kg*g*.05)
    post=traction(goal)
    near(post[1],r['snap_yaw_Nm'])
    ok=(abs(goal)*1.5*l<=post[3] and abs(goal)*1.5*(1-l)<=post[4])
    assert int(ok)==int(r['ideal'])
    stat[pair]+=ok
    mt[pair]=max(mt.get(pair,0),abs(goal)*1.5*.1*(1-l))
    yaw0[pair]=max(yaw0.get(pair,0),abs(post[1]))
    F=goal
    for _ in range(100):
        f,Y,n,_,_=traction(F)
        if abs(d*f-F)<1.e-8:break
        F=d*f
    else:raise AssertionError(r)
    corr[pair]=max(corr.get(pair,0),abs(Y))
    change[pair]=max(change.get(pair,0),abs(Y-post[1]))
    mins[pair]=min(mins.get(pair,1e6),n)
for k in sorted(stat):
    print('D200 kg lost /54 stop, required right Nm before splitting, peak abs yaw source and corrected Nm, max change Nm, min N',k,stat[k],*[round(m[k],3)for m in (mt,yaw0,corr,change,mins)])

