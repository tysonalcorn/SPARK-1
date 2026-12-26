"""Analytic challenges. SI except geometry mm. Never a qualification or control model."""
from bounds import *
def calc():
 A=[];B=[];L=[];T=[];W=[];O=[];N=[]
 high=float(rows('rotating')[-1]['kg'])
 for kg,Z in product([3.314456,4.479,5.386,high],[1086.5,1130]):
    fr=4.5*m.sqrt(2)*9.81*kg;fa=5.5*9.81*kg;M=fr*(Z-952.5)+fa*70.71
    E=fr+2*M/87.5;assert fa/E<1.5
    for f in [1,1.5,3]:
        load=E+.44*fa
        A.append(dict(kg=kg,Z=Z,horizontal_N=fr,vertical_N=fa,moment_Nm=M/1000,yaw_Nm=fr*.07071,Pr=E+.45*fa,P0=load,load_factor=f,static_factor=27700/f/load,release=0))
    if Z!=1130:continue
    for g,gap,sag in product([1,5.5],[.8,1.2],[.10,.25,.5]):
        F=2*g*kg*9.81*(gap+sag)/sag
        # Deliberately unfavorable first touch at ONE column. No simultaneous radial credit.
        bending=F*(107-95.7)
        # two cap bolts pitch along the transverse axis, so no leverage on the cantilever axis. Heel approx X=114.
        bolt=F*(114-95.7)/(2*(114-107))
        B.append(dict(kg=kg,g=g,gap=gap,sag=sag,F_N=F,section_Nmm=bending,nominal_bridge_MPa=bending*6/(20*8.5**2),stress_MPa_4mm_net=bending*6/(20*4**2),single_contact_MPa_at_2p5mm_land=F/(20*2.5),bolt_N_each=bolt,M4_nom_MPa=bolt/8.78,release=0))
    torque=fr*.07071
    for n,dt in product([1,2],[0,.25,.5]):
        # stroke across the drive face at R96. Free travel and a conjectural .10mm spring displacement. Peak is NOT static force.
        p=torque/(.096*n);lin=96*m.radians(dt)
        fmax=2*p*(lin+.10)/.10
        L.append(dict(kg=kg,dogs=n,free_deg=dt,yaw=torque,steady_N=p,contact_area_mm2=2.9*6,steady_MPa=p/(2.9*6),model_dynamic_peak_N=fmax,peak_MPa=fmax/(2.9*6),release=0))
 for J,rpm,tau,lag,limit in product([.09,.18,.75],[1,3],[1.65,4.24,19.77,high*9.81*4.5*m.sqrt(2)*.07071],[.03,.06,.15],[9,8.1,7.2,6.3,15.75]):
    w=rpm*m.pi/30;wc=w+tau*lag/J
    coast=w*lag+.5*tau*lag**2/J
    stop=.5*J*wc**2/(limit-tau)if limit>tau else None
    d=m.degrees(stop+coast)if stop else None
    T.append(dict(inertia=J,rpm=rpm,load=tau,lag_ms=round(lag*1000),torque=limit,contact_rpm=wc*30/m.pi,travel_deg=d if stop else 'unbounded',J=limit*stop if stop else 'unbounded',within10=int(bool(d)and d<=10),release=0))
 for target,kt,r,duty in product([1.65,2.4,4.24],[.641,.641*.90],[1.60,1.60*1.10*(1+.00393*60)],[1,98.2/469.37856]):
    i=target/kt;P=1.5*r*i*i
    W.append(dict(torque=target,Kt=kt,Rll=r,energized_fraction=duty,Arms=i,Arms_rms=i*m.sqrt(duty),Cu_on=P,Cu_avg=P*duty,fixture_rise_K=P*duty*1.60,mechanical_W_1rpm=target*m.pi/30,hold_rail_W=(P+target*m.pi/30)/.85+9.3,simultaneous_pick_W=(P+target*m.pi/30)/.85+83.4,release=0))
 for volts,rpm,torque in [(24,200,2.38),(48,500,2.35)]:O.append(dict(TBM2G='11513A',bus=volts,wdg_C=85,rpm=rpm,torque=torque,relative=torque/1.65,release=0))
 for stage,part in product(['fitted','one_absent'],['L28-F','deck']):
    # all nominal group or one station lost, no prying or allowance for half-height underhead seats
    if part=='L28-F':
        pts=[[59*m.cos(i*m.pi/3+m.pi/6),59*m.sin(i*m.pi/3+m.pi/6)]for i in range(6)]
        kg=float(next(x['kg']for x in rows('mass')if x['model']=='inert'and x['basis']=='head'));z=884
    else:
        pts=[(x,y)for x,y in [(-62,125),(62,125),(-72,-125),(-52,-125),(52,-125),(72,-125)]]
        kg=float(next(x['kg']for x in rows('mass')if x['model']=='locked'and x['basis']=='head'));z=865
    for loss in ([-1]if stage=='fitted'else list(range(6))):
        H=np.array([[1,x,y]for j,(x,y)in enumerate(pts)if j!=loss])
        for az in range(0,360,5):
            Fa=kg*9.81*5.5;Fr=kg*9.81*4.5*m.sqrt(2);moment=Fr*(1130-z)+Fa*70.71
            r=H@np.linalg.solve(H.T@H,[Fa,moment*m.cos(m.radians(az)),moment*m.sin(m.radians(az))])
            N.append(dict(part=part,case=stage,missing=loss,azimuth=az,kg=kg,peak_N=max(r),opening_N=max(0,-min(r)),horiz_per_N=Fr/len(H),release=0))
 for n,a in [('bearing',A),('impact',B),('transport',L),('braking',T),('copper',W),('voltage',O),('joint',N)]:save(n,a)
 print('bearing',A[-1]);print('contact',B[-5]);print('key',L[-5])
 print('stop',[round(r['travel_deg'],3)for r in T if r['inertia']==.09 and r['rpm']==1 and r['load']==4.24 and r['torque'] in [9,6.3]])
 print('elec',W[6])
 for part in ('L28-F','deck'):
    print(part,[(state,max(x['opening_N']for x in N if x['part']==part and x['case']==state))for state in ('fitted','one_absent')])
if __name__=='__main__':calc()
