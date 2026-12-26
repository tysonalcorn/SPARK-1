# SPDX-License-Identifier: MIT
from balance import *
def plan():
    ss=read((home/'input'/'shell-mass.csv').read_bytes())
    changes=[('S46 body includes jaws',sum(v(t)for t in ss)),('J24 service pads',sum(v(t,'g')for t in data('guard_mass') if t['fixture']=='0')),('L24 final rotor',vec(.842693249,0,0,945.9731692420596)-vec(.839007992,0,0,946.1421587158766))]
    delta=sum(v(t)for t in data('mass90'))
    cost=sum(v(t)for t in data('rack_mass'))
    led=changes+[('HJ2 90 full root',delta),('complete saddle option excluding rails and relief',cost)]
    save('alloc',[dict(scope=k,kg=t[0],x=t[1]/t[0],y=t[2]/t[0],z=t[3]/t[0])for k,t in led])
    print('weights',[(k,round(t[0],4))for k,t in led])
    results=[];evalbase=[]
    for r in data('mass'):
        if r['wheel']!='5' or r['bay']!='20':continue
        a=v(r)+sum(t for k,t in changes)
        if r['shoulder']=='90':a+=delta-vec(.43,-12.6,-263,930)
        for k,q in [('embedded',a),('recentered',a+cost-vec(cost[0],0,0,205)),('no_reserve_credit',a+cost)]:
            m,x,y,z=q
            entry=dict(pose=r['pose'],shoulder=r['shoulder'],scope=k,kg=m,x=x/m,y=y/m,z=z/m,residual=110-m,remaining_bay=20-cost[0]if k=='recentered'else '',reserve_if_hub_doubled=110-m+.128153497)
            results.append(entry)
            if k!='no_reserve_credit':evalbase.append(entry)
    save('final_mass',results)
    stat=[]
    for r,(sx,sy) in product(evalbase,wheels):
        # Global support polygon bound, full azimuth including edge normals. A change of active tripod can occur at the old diagonal.
        sign=np.array([sx/half,sy/track])
        nhat=sign/np.linalg.norm(sign)
        D=np.array([shiftX,sy*arm])@nhat
        opp=[v for p,v in wheels.items() if p!=(sx,sy)]
        D2=hypot(D,3);a=atan2(3,D)
        catch=nhat*(D2-D)+[shiftX,sy*arm]
        eq=ConvexHull([*opp,catch]).equations
        for ax,contact in [(0,0),(.05,0),(.10,0),(0,22.2)]:
            # Euclidean z-force offset bound for 1% slope, acceleration and independent contact. Worst-case box intersects each normal.
            d=np.array([r['x']+13,r['y']])
            Z=r['z']+4
            boxerr=24
            g=Z*(ax+.01)+1.5*contact*1219.2/(G*r['kg'])
            base=-(eq[:,:2]@d+eq[:,2])
            err=abs(eq[:,:2]).sum(axis=1)*boxerr+g+Z*sin(a)
            margin=min(base-err)
            stat.append(dict(pose=r['pose'],shoulder=r['shoulder'],scope=r['scope'],sx=sx,sy=sy,ax=ax,contact=contact,
             arrest_deg=degrees(a),margin=margin,positive=int(margin>0)))
    save('azimuth',stat)
    for key,force in [(0,0),(.05,0),(.1,0),(0,22.2)]:
        p=[q['margin']for q in stat if q['ax']==key and q['contact']==force]
        print(key,force,round(min(p),3),sum(a<0 for a in p))
def hardware():
    q=[]
    for mass,shock,n in product([4.6,5.5],[1,3,6],[1,2]):
        F=1.5*mass*G*shock/n
        # Rear and front centres not equally spaced. One support case covers full reaction.
        moment=F*89.5
        bolt=hypot(5000+1.5*moment/18,math.sqrt(3)*F)
        q.append(dict(kg=mass,n=n,g=shock,N=F,Nm=moment/1e3,
         beam_MPa=6*moment/(12*11**2),deflect_mm=F*(89.5**3)/(3*69000*(12*11**3/12)),M6_equivalent=bolt,M6_88=11600-bolt,M4_direct=F))
    save('saddle_load',q)
    a=[]
    for T,n in product([25,33,50,102,191],[1,3,6,12]):
        for joint,R,t in [('motor',42,3),('sleeve',48,3),('output',31,10.5)]:
            F=T*1000/n/R
            a.append(dict(T=T,bolts=n,connection=joint,N=F,pressure_MPa=F/3/t,von_mises_N=hypot(1200,F*math.sqrt(3)),slip_mu=F/1200,root_MPa=math.sqrt(3)*F/5.03))
    save('spreader',a)
def energy():
    inp=read((home/'input'/'g46_energy.csv').read_bytes());a=[];m=[]
    for q in inp:
        # 4 x 12.8 V x 9 Ah, nominal-Wh duty scenario only.
        for pct in [.75,.65]:
            cap=4*12.8*9*pct*.8
            a.append(dict(mode=q['mode'],task=q['route'],legs=q['n'],leg=q['j'],V=q['OC'],growth=q['growth'],usable=pct,U_Ah=float(q['upper_Ah']),marginU_Ah=20*pct*.8-float(q['upper_Ah']),
                D_Wh=float(q['sourceD_Wh']),marginD_Wh=cap-float(q['sourceD_Wh']),rating_Wh=cap))
    save('split_energy',a)
    for oc,I in product([42,44,48,51.2,58.4],[5,10,15]):
        m.append(dict(V=oc,A=I,Vterm=oc-I*.4,P=I*(oc-I*.4),heat=I*I*.4,margin=oc-I*.4-40))
    save('split_sag',m)
if __name__=='__main__':plan();hardware();energy()
