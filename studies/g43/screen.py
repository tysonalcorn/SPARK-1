# SPDX-License-Identifier: MIT
"""G43. Mechanical, power and dimensional screens. No control software."""
from itertools import product
from common import *
from math import tan,radians,sqrt,hypot,pi,cos
g=9.80665
def F(x):return float(x)
def evaluate(src,out):
    write(out,'inputs',[dict(file=k,sha256=sha256(get(src,k)).hexdigest()) for k in PINS])
    def ee(k):return read(member(src,'EE42','hardware/electrical/ee42/data/'+k+'.csv'))
    l=[r for r in read(member(src,'L20','all-mass.csv')) if not r['role'].startswith('bench')]
    m=sum(F(r['g']) for r in l)/1000
    assert len(l)==730 and abs(m-8.505291381)<1e-8
    z0,z1=[sum(F(r['g'])*F(r[key])for r in l)/(1000*m)for key in ('zmin','zmax')]
    packs={r['pack']:(F(r['pack_kg']),F(r['case_h']))for r in ee('mass')if r['base']=='MP400'and r['pack'] in ('N40','N50','N60')}
    packs.update({'none':(0,0)})
    adapter=read(member(src,'G42','studies/g42/results/adapter.csv'))
    plate=sum(F(q['g'])for q in adapter if not q['id'].startswith('post')or q['id'].endswith('end'))/1000
    assert 3.37<plate<3.38
    stock=4.632*.0247*.45359237/.0254
    # (base, kg, deck, rated, OEM Wh, standby W, motion W, port V, port A, total W)
    platforms=[
       ('Apollo2',40,277,80,705.6,25,45,24,10,280),
       ('Hermes48',60,357,50,44.8*29.4,32,62,48,30,1400),
       ('Hermes24',40,276,50,480,32,62,24,10,240),
       ('MP400',70,411,100,1200,None,None,24,5,None),
       ('RB1',30,251,50,720,None,None,None,None,None)]
    mass=[];phase=[];mission=[]
    high={x['phase']:F(x['load_W'])for x in ee('phase')if x['profile']=='high'}
    t=2/.06
    cell=[('start',180,1),('localize',300,0),('interroom',t,1),('stationary scan',900,0),('restart',30,1),('hold',270-t,0),('isolate',120,0)]
    phases={'cell':[(x,y,high[x]+10,a)for x,y,a in cell]}
    for q in ['combined','high','stress']:
        wave=[]
        for r in ee('phase'):
            if r['profile']!=('combined' if q=='combined' else 'high') or F(r['seconds'])<=0:continue
            x=r['phase'];w=F(r['load_W'])
            if q=='stress':
                if x in ('moving scan','moving revisit'):w=high['stationary scan']
                if x in ('door path','door sill'):w=high['door contact']
                w+=10
            wave.append((x,F(r['seconds']),w,int(r['state']in('boot','roll','turn','resume','arm','lip'))))
        phases[q]=wave
    for base,b,h,rating,wh,idle,moving,V,I,total in platforms:
        allow=min(rating,110-b)
        for pack,(p,hp) in packs.items():
            mass.append(dict(base=base,base_kg=b,deck_mm=h,rating_kg=rating,upper_cap_kg=allow,pack=pack,pack_kg=p,neck=m,plate_proxy=plate,stock_proxy=stock,after_pack_neck=allow-p-m,after_plate=allow-p-m-plate,after_stock=allow-p-m-plate-stock))
        if idle is None:continue
        for q,seq in phases.items():
            hours=sum(s for _,s,_,_ in seq)/3600
            active=sum(s*a for _,s,_,a in seq)/3600
            load=sum(s*w for _,s,w,_ in seq)/3600
            peak=max(w for _,_,w,_ in seq)
            assert (abs(hours-.5)<1e-7 and abs(load-87.105512)<.0001)if q=='cell' else abs(hours-7.822976)<1e-6
            for eff in (1,.90):
                for motion_scale in (1,1.5):
                    demand=active*moving*motion_scale+(hours-active)*idle
                    def room(a):return min(200 if base=="Hermes24" else V*I,total-(moving*motion_scale if a else idle))
                    seconds=sum(s for x,s,w,a in seq if w/eff>room(a))
                    residual=min(room(a)-w/eff for x,s,w,a in seq)
                    for use in [.75,.65]:
                        reserve=wh*use*.8
                        mission.append(dict(base=base,profile=q,usable=use,eff=eff,move_factor=motion_scale,h=hours,active_h=active,base_demand=demand,rail_load_Wh=load,rail_peak_W=peak,available_Wh=reserve,split_base_margin=reserve-demand,shared_margin=reserve-demand-load/eff,shared_interface_residual_W=residual,over_seconds=seconds))
        for x,s,w,a in phases['cell']:
            available=min(200 if base=="Hermes24" else V*I,total-(moving if a else idle))
            phase.append(dict(base=base,phase=x,s=s,active=a,load_W=w,port_bound_W=available,ideal_spare_W=available-w,spare90_W=available-w/.90))
    for k,tb in [('mass',mass),('energy',mission),('cell',phase)]:write(out,k,tb)
    p=read(member(src,'EE42','hardware/electrical/ee42/data/overlap.csv'))
    q=[]
    for pack,energy in [('N40',1920),('N50',2400),('N60',2880)]:
        for profile,use in product(['combined','high'],[.75,.65]):
            rows=[r for r in p if r['profile']==profile]
            whs=[energy*use*.8-F(r['payload_Wh']) for r in rows]
            q.append(dict(pack=pack,profile=profile,use=use,n=len(rows),energy_ok=sum(u>=0 for u in whs),joint_40V_ok=sum(u>=0 and F(r['loaded_V'])>=40 for u,r in zip(whs,rows)),min_margin=min(whs),max_margin=max(whs),min_V=min(F(r['loaded_V'])for r in rows)))
    write(out,'isolated',q)
    # preserve G42 plate only as equivalent mass, no post duplication
    # optimistic stack: Fictitious 13 mm adapter directly above the raised-controls deck, no new carrier
    ledger=[]
    for pack,(p,hp) in packs.items():
        for h in [277,317]:
            for bound,z in [('low',z0),('high',z1)]:
                for frame,stock_z in [(0,0),(stock,600)]:
                    mass0=40+m+plate+p+frame
                    J=40*100+m*z+plate*(h+6.5)+p*(h+13+hp/2)+frame*stock_z
                    for z_extra in [400,600,800,930]:
                        d=300*mass0-J
                        ledger.append(dict(pack=pack,bound=bound,deck_proxy=h,neck_z=z,neck_mass=m,stock=frame,kg_without_extra=mass0,z_without_extra=J/mass0,moment_left_kg_m=d/1000,remaining_mass=110-mass0,z_extra=z_extra,max_extra_kg_by_CG=d/(z_extra-300),z_if_add10=(J+10*z_extra)/(mass0+10),z_if_add20=(J+20*z_extra)/(mass0+20),slope_moment_kg_m=(180*mass0-J)/1000))
    write(out,'balance',ledger)
    guard=[]
    for item,u,z in [('empty',0,0),('low gauge',5,360),('neck only low',m,z0),('neck only high',m,z1),('full 70',70,414.2857143)]:
        W=(40+u)*g
        for v,a,dt,dec in product([.06,.7],[0,.3],[.1,.3],[.15,.5]):
            J=40*100+u*z;zc=J/(40+u)
            speed=v+a*dt;dist=v*dt+.5*a*dt**2+speed**2/(2*dec)
            d=zc*dec/g
            guard.append(dict(item=item,upper=u,combined_z=zc,z300_margin=300-zc,z180_margin=180-zc,v=v,accel=a,delay=dt,dec=dec,distance=dist,E_trans_J=.5*W/g*speed**2,additional_tip_projection_mm=d,edge_required_38mm_offset_20margin=d+58))
    write(out,'prototype',guard)
    return m,plate,stock
def alternative(src,out,common):
    m,plate,stock=common
    partial=[]
    drivepack=26.9*.45359237
    for n40,df,ch in product([0,11.1,13.8,16.6],[.9,1,1.1],[6,12,18]):
        base=2*7.3*df+2*.7+drivepack+ch
        partial.append(dict(payload_pack_kg=n40,tolerance_factor=df,undocumented_chassis_kg=ch,drive_source_kg=drivepack,base_kg=base,available_mass_kg=110-base,all_else_after_neck_kg=110-base-m-n40,after_stock_and_plate=110-base-m-n40-plate-stock))
    write(out,'kit',partial)
    balance=[]
    for M,lam,x,y,z,fa,ra in product([90,110],[.55,.65,.75],[-.038,.038],[.05,.08],[.4,.55],[0,90,180,270],[0,90,180,270]):
        # Parametric load sharing problem. Neither suspension stiffness nor contact travel is known.
        xf=.205+.036*cos(radians(fa));yf=.036*math.sin(radians(fa))
        xr=-.205+.036*cos(radians(ra));yr=.036*math.sin(radians(ra))
        b=.240
        xe=x+z*.30/g
        nf=(xe-(1-lam)*xr)/(xf-xr);nr=1-lam-nf
        nl=.5*(lam+(y-nf*yf-nr*yr)/b);nn=lam-nl
        assert abs(nf+nr+nl+nn-1)<1e-8 and abs(xf*nf+xr*nr-xe)<1e-8 and abs(yf*nf+yr*nr+b*(nl-nn)-y)<1e-8
        P=[(xf,yf),(0,b),(xr,yr),(0,-b)]
        margins=[]
        for (a,c),(d,e) in zip(P,P[1:]+P[:1]):margins.append(((d-a)*(y-c)-(e-c)*(xe-a))/hypot(d-a,e-c))
        # inertia plus assumed downhill disturbance, no credit for incidental drag or restoring yaw.
        stop=M*(.3+g*.01)
        # left and right braking forces for zero net yaw about the offset mass center
        left=stop*(b+y)/(2*b);right=stop-left
        mu=1.5*max(left/(M*g*nl),right/(M*g*nn))
        balance.append(dict(mass=M,driven=lam,x=x,y=y,z=z,front_angle=fa,rear_angle=ra,nf=nf,nr=nr,nl=nl,nright=nn,min_corner=min(nf,nr,nl,nn),edge_margin_mm=min(margins)*1000,min_mu_stop=mu,M_left_design=left*1.5*.0625,M_right_design=right*1.5*.0625,one_remaining_yaw_best=stop*(b-y),one_remaining_yaw_worst=stop*(b+y),screen=int(min(nf,nr,nl,nn)>=.03 and min(margins)>=.020 and mu<=.35)))
    write(out,'support',balance)
    toe=[]
    # Distinct straight approach, no brakes, casters trailing. Attack one obstacle at a time.
    for M,lam,off,load,h in product([90,110],[.55,.65,.75],[0,.05],[0,.038],[0,.003,.00635,.0127,.02]):
        nf=(load+(1-lam)*.241)/.41
        nl=(lam+off/.240)/2
        nr=lam-nl
        for obstacle in ['front passive','paired driven','one driven']:
            r=.050 if obstacle=='front passive' else .0625
            lever=sqrt(2*r*h-h*h)
            W=M*g
            # Passive obstacle requires horizontal drawbar pull. Driven obstacle uses separate pivot moment.
            draw=W*(.055+(nf*lever/(r-h) if obstacle=='front passive'else 0))
            # assume equal wheel share of rolling resistance and drawbar pull for the centered resistance comparison
            L=1.5*(.0625*draw/2+(W*nl*lever if obstacle!='front passive' else 0))
            R=1.5*(.0625*draw/2+(W*nr*lever if obstacle=='paired driven' else 0))
            toe.append(dict(M=M,driven=lam,lat=off,forward=load,h_mm=h*1000,case=obstacle,nf=nf,left=nl,right=nr,horizontal_pull_N=draw,factored_L=L,factored_R=R,passive_equal_pull_mu=1.5*draw/(2*W*nr) if obstacle=='front passive' else '',ref16_margin=16.875-max(L,R),peak37_margin=37-max(L,R)))
    write(out,'toe',toe)
    # Independent curved yaw or motion is not approved. Force demand below is a sizing question only.
    cases=[]
    for base,cap,b in [('Apollo2',7,.20),('SWD125',16.875,.240)]:
        r=.08255 if base=='Apollo2' else .0625
        for M,y,mu,frac in product(([45,90,110] if base=='Apollo2'else [90,110]),[0,.05],[.35,.60],[.55,.70]):
            RR=M*g
            nlow=(frac-y/b)/2
            for drag in [.03,.055]:
                torque=r*M*(drag*g+.15)/2*1.5
                cases.append(dict(base=base,kg=M,half_track_assumed=b,y=y,mu=mu,driven_fraction=frac,drag=drag,min_load_fraction=nlow,tire_torque=mu*nlow*RR*r,torque_demand=torque,reference=cap,proxy_ratio=min(cap,mu*nlow*RR*r)/torque,crawl_rpm=.06*60/(2*pi*r)))
    write(out,'floor',cases)
def processes(src,out):
    screw=read(member(src,'S42','studies/s42/results/full-lip.csv'))
    assert sum(int(r['bind'])for r in screw)==36
    fit=[]
    for bias,tilt,loss,grip in product([0,.025,.05,.1,.12],[.10,.20,.25,.50],[0,.025,.05],[4.5,4.75]):
        c=radians(tilt)
        gap=2.63-loss-bias-2.5/cos(c)-grip*tan(c)
        fit.append(dict(bias=bias,tilt=tilt,radial_loss=loss,depth=grip,gap=gap,margin_to_050=gap-.05))
    write(out,'lip',fit)
    sh=[]
    for dz,spacer,strut,flat,screw_d,bore,axis,angle in product([0,.05],[-.1,.1],[-.2,.2],[0,.127,.381],[7.951,8],[9.3,9.5],[.2,.38],[.2,.5,1]):
        phi=radians(angle);H=20+strut
        clearance=bore/2-screw_d/2/cos(phi)-axis-H*tan(phi)
        float_z=(25+dz)*cos(phi)-H-(4+spacer)-flat-8.2*math.sin(phi)
        # Nominal overlap of the smallest collar on a continuous circular opening. Slot interrupts the real annulus.
        overlap=15.6/2-bore/2-(bore-screw_d)/2-(8.5-screw_d)/2
        sh.append(dict(shoulder=25+dz,collar=4+spacer,rail=H,raised_surface=flat,screw=screw_d,bore=bore,axis=axis,tilt=angle,radial=clearance,min_z=float_z,nominal_overlap=overlap,positive=int(min(float_z,clearance)>0)))
    write(out,'keeper',sh)
    # Small-work restraint demand at rigid support. Bench disturbance only. No inference of force capacity.
    bench=[]
    for title,stem in [('corner43','rail'),('panel43','sample')]:
        parts=read(get(src,title+'.csv'));parts=parts[:next(i for i,r in enumerate(parts)if r['id']=='bed')]
        # All-steel volume comparison except rail taken at catalog blank weight.
        mass=sum(.230*.0247*.45359237/.0254 if r['id'].startswith(stem)else F(r['mm3'])*7.85e-6 for r in parts)
        for play,stop,accel in product([.75,1.,1.35],[.1,.3],[1,3]):
            demand=mass*accel*g*(1+play/stop) # energy average for post-contact arrest at chosen compliance
            bench.append(dict(case=title,comparison_kg=mass,initial_play=play,stop=stop,accel_in_g=accel,one_shoulder_N=demand,neck_shear_MPa=demand/20.1,under_shoulder_MPa=demand/(pi/4*(7.951**2-6.6**2)),bending_proxy_MPa=32*demand*25/(pi*4.77**3)))
    write(out,'restraint',bench)
if __name__=='__main__':
    src,out=sys.argv[1:]
    common=evaluate(src,out);alternative(src,out,common);processes(src,out)

