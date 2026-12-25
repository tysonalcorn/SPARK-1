"""Endpoint and load-path challenges. No tightening or strength rating."""
import csv
from itertools import product
from math import pi, radians, tan, hypot
from pathlib import Path
import numpy as np

D=Path(__file__).resolve().parent
def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))
def save(name,data):
    with (D/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader()
        for r in data:
            w.writerow({k:round(v,7) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})

def ends(mid,err):
    return (mid-err,mid+err) if err else (mid,)

def endpoints():
    tests=[]
    for screened,primary in product((0,1),repeat=2):
        kind='M8' if primary else 'M5'
        pitch=1.25 if primary else .8
        d=.05 if screened else .10
        error=.15 if screened else (.42 if primary else .35)
        w=ends(1.60,.05 if screened else .20) if primary else (0.,)
        length=18 if primary else 16
        for l,a,b,t,h,tail,entry,blank in product(ends(length,error),ends(8,d),w,ends(10,d),
                ends(4.5,d) if primary else (0.,),(0.,pitch*(1.25 if screened else 2)),
                (.35,.5),(0.,4.5 if screened else 6.0)):
            gross=l-a-b
            # Only the overlap between complete external and complete internal threads counts.
            end=min(gross-tail,t-.50)
            start=max(entry-h,blank-a-b)
            full=end-start
            below=end-max(0.,start)
            assert full>0 and t>gross
            tests.append(dict(station=kind,screened=screened,L=l,deck=a,washer=b,rail=t,boss=h,
                              terminal_loss=tail,mouth_loss=entry,underhead_loss=blank,inset=t-gross,
                              start_below_seat=start,end_below_seat=end,full=full,below_pad_only=below,
                              full_pitches=full/pitch))
    save('threads',tests)
    worst={}
    for k,g in product(('M8','M5'),(0,1)):
        selected=[r for r in tests if r['station']==k and r['screened']==g]
        values=[min(r[j] for r in selected) for j in ('inset','full','below_pad_only','full_pitches')]
        print(k,g,len(selected),np.round(values,4))
        if g:
            worst[k]=values
    assert worst['M8'][1]>=9.6 and worst['M5'][1]>=6.0
    return worst

def fits():
    tests=[]
    # Adverse diameters. mm, common lateral error budget includes in-plane rotation.
    for band,datum,runout,heat,drift,yaw in [('screened',.08,.03,20,.03,.02),
                                              ('marginal',.12,.05,30,.05,.04),
                                              ('fault',.20,.10,50,.1,.1)]:
        for x,y in product((-62,62),(-136,138)):
            radius=hypot(x,y)
            shift=datum+runout+12e-6*radius*heat+drift+radius*radians(yaw)
            # Include root fillet maximum on pilot. Ignore extra Y relief of obround.
            pilot=((11.90 if x<0 else 12.50)-.05-10.65)/2-.22-shift
            b5=(6.60-.05-5)/2-shift
            head5=(8.30-6.65)/2-shift
            top8=(9.9-.05-8)/2-shift
            tests.append(dict(band=band,x=x,y=y,total_offset=shift,root_gap=pilot,
                         shaft8_gap=top8,shaft5_gap=b5,backup_radial_land=head5,
                         pilot_roof_gap=5.35-4.55))
    save('fits',tests)
    for b in ['screened','marginal','fault']:
        val=min(r['root_gap'] for r in tests if r['band']==b)
        print('radial',b,val)
        assert (val>0)==(b=='screened')

def loads(worst):
    # One missing anchor. Continuous direction extrema of a rigid equal-stiffness plane.
    # Include the entire new rail mass in the lower six-bolt group.
    rail=sum(float(r['g']) for r in read(D/'register.csv'))/1000
    tests=[]
    for layer,z,stations,mass in [
        ('upper',875,list(product((-62,62),(-136,138))),0),
        ('lower',865,[(62*s,125) for s in (-1,1)]+list(product((-72,-52,52,72),[-125])),rail)]:
        for case,v,h,touch in [('gravity',1,0,0),('touch',1,0,20),('shock',2,1,0),
                               ('exception',4.5,4.5,0),('reverse',-4.5,4.5,0)]:
            W=5.2*9.80665*v
            I=5.2*9.80665*h
            M=I*(980-z)+touch*(1054.7-z)+mass*9.80665*h*(870-z)
            total=W+mass*9.80665*v
            B=np.array([[total,0,0],[20*W,M,0],[5*W,0,M]])
            for missing in [None]+stations:
                active=np.array([a for a in stations if a!=missing])
                A=np.column_stack((np.ones(len(active)),active))
                R=A @ np.linalg.solve(A.T @ A,B)
                assert abs(A.T@R-B).max()<1e-7
                tension=np.hypot(R[:,1],R[:,2])-R[:,0]
                uplift=max(0.,max(tension))
                tests.append(dict(layer=layer,case=case,lost=str(missing),total_vertical_N=total,
                            lateral_N=I+touch+mass*9.80665*h,peak_tension_N=uplift,
                            pry_challenge_N=2*uplift,peak_station=str(active[tension.argmax()].tolist())))
    save('reactions',tests)
    demand=max(r['pry_challenge_N'] for r in tests if r['layer']=='upper')
    assert abs(demand-692.12805)<.002
    print('prying sensitivity, upper lower',demand,max(r['pry_challenge_N']for r in tests if r['layer']=='lower'))
    rows=[]
    # Local thread screens under hypothetical existing preload. No flange friction credit.
    for preload in (0,1000,2000,5000,10000):
        F=demand+preload
        # One-pitch and two-pitch equivalent distributed flank pressure.
        for n in (1,2):
            ri,ro=4.125,5.275
            press=F*tan(radians(30))/(2*pi*ri*1.25*n)
            hoop=press*(ro**2+ri**2)/(ro**2-ri**2)
            area=pi*(ro**2-ri**2)
            # Full load in the boss annulus, including radial compression.
            axial=F/area
            vm=((hoop-axial)**2+(axial+press)**2+(hoop+press)**2)**.5/2**.5
            rows.append(dict(preload_N=preload,total_N=F,turns=n,radial_MPa=press,hoop_MPa=hoop,
                axial_MPa=axial,equivalent_MPa=vm,
                thread_MPa=F/(pi*6.647*worst['M8'][1]/2),
                pad_only_MPa=F/(pi*6.647*worst['M8'][2]/2),
                backup_all_MPa=F/(pi*4.134*worst['M5'][1]/2)))
    save('stress',rows)
    print('boss 1P',[(r['total_N'],round(r['hoop_MPa'],2),round(r['equivalent_MPa'],2))for r in rows[::2]])
    # Strip sensitivities, independent assumptions. Linear elastic and small deflection only.
    data=[]
    for state,L,b,t in [('pad',13.,12.,6.45),('end_anchor_lost',263.,7.8,9.95)]:
        for case in ('touch','reverse'):
            F=max(r['pry_challenge_N'] for r in tests if r['layer']=='upper' and r['case']==case)
            inertia=b*t**3/12
            data.append(dict(state=state,case=case,F_N=F,L=L,b=b,t=t,
                stress_MPa=F*L*t/(2*inertia),tip_mm=F*L**3/(3*210000*inertia)))
    save('strip',data)
    print(data)

if __name__=='__main__':
    fits()
    loads(endpoints())
