"""Static station and trigger sensitivities only. SI force, mm, MPa."""
from pathlib import Path
import numpy as np
from math import pi,sqrt,radians,sin
import csv,sys
root=Path(__file__).resolve().parent
out=Path(sys.argv[1])
def read(p):return list(csv.DictReader(p.read_text().splitlines()))
def write(name,rows):
    with (out/(name+'.csv')).open('w',newline='')as h:
        w=csv.DictWriter(h,list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:round(float(v),8)if isinstance(v,(float,np.floating))else v for k,v in r.items()})
g=9.80665
E=68900
# Rigid cap on four unilateral tube/rod pairs, no preload credit. The
# equivalent force at (82,87) includes a pessimistic offset of self-weight.
A=np.array([[1,x-441,y-112]for x in (363,519)for y in (101,123)])
def solve(F,area,tension=1):
    k0=area*E/183.95
    kt=tension*200000*36.6/220
    k=np.full(4,k0)
    h=np.array([1,82-441,87-112])
    for _ in range(12):
        d=np.linalg.solve(A.T@(k[:,None]*A),h*F)
        k=np.where(A@d>0,k0,kt)
    R=k*(A@d)
    assert max(abs(A.T@R-h*F))<1e-6
    return h@d,R
align=[r for r in read(root/'section/g37/alignment.csv')if float(r['extra_loss_mm'])==0]
assert len(align)==2
data=[]
for row in align:
    F=float(row['load_N'])
    V=float(row['vertical_N'])
    sag=.30-float(row['remaining_mm'])
    for mode,area in [('tube',pi*(19.05**2-12.7**2)/4),('riser',32*21-pi*4.5**2),
                      ('quarter_effective',(32*21-pi*4.5**2)/4)]:
        for frac in [1,.5]:
            disp,R=solve(V,area,frac)
            # Exterior sole to ground. Simplified rigid base, symmetric bolt axial stiffness.
            foot=np.array([[1,x-446.5,y-123.5]for x in (334,559)for y in (86,161)])
            ef=np.array([1,82-446.5,87-123.5])
            force=V+50 # additional eccentric cap / stand gravity screen
            support=foot@np.linalg.solve(foot.T@foot,force*ef)
            assert abs(sum(support)-force)<1.e-6
            boltgap=sum(support**2)/(force*(200000*58/40))
            # Uplift at the aft shoe bolt. Bound a separate roll couple
            # reacted across the full 23 mm seat. Prying remains unknown.
            bolt=V*((337-82)/(543-337)+(96-87)/(119-96))
            data.append(dict(case=row['case'],variant=mode,stud_stiffness=frac,external_N=F,
                toe_self_N=V-F,elastic_toe_mm=sag,post_set_mm=disp,
                max_post_N=max(R),post_MPa=max(R)/area,stud_tension_N=-min(R),stud_MPa=-min(R)/36.6,
                shoe_uplift_N=bolt,shoe_MPa=bolt/36.6,foot_uplift_N=-min(support),
                foot_MPa=-min(support)/58,foot_axial_mm=boltgap,
                remaining_mm=.30-sag-disp-boltgap,
                with_050_distortion_mm=.25-sag-disp-boltgap,release=0))
write('foundation',data)
deflections=[]
for F in [7.1*3*g,1000]:
    # Simply supported secondary contact under central tongue. No credit
    # for central support in loss mode. Constant rectangular clear span.
    mm=F*180**3/(48*E*44*29.9**3/12)
    comp=.5*F*172/(E*pi*(37**2-11**2)/4)
    sig=.25*F*180*6/(44*29.9**2)
    deflections.append(dict(N=F,clearance=.10,beam_mm=mm,post_mm=comp,total_mm=.10+mm+comp,
        stress_MPa=sig,release=0))
write('cradle',deflections)
# Travel and lock sensitivities. No brake credit from hand spindle friction.
arrest=[]
for row in data:
    if row['external_N']!=1000 or row['variant']!='riser':continue
    K=1000/(.3-row['remaining_mm'])
    for drop in [.3,.5,.6,1.5]:
        for m in [5.905,7.1]:
            F=m*g
            peak=F+sqrt(F*F+2*K*drop*F)
            arrest.append(dict(kg=m,gap_mm=drop,stud=row['stud_stiffness'],k_Nmm=K,peak_elastic_N=peak,
                      margin_to_comparison_N=1000-peak,travel_mm=peak/K,release=0))
write('drop-energy',arrest)
limits=[]
for free in [1,16,32]:
    for force in [0,25,100]:
        for stop in [.25,1]:
            m=7.1+1.654+.994+.445+.1
            P=force+m*g*sin(radians(2))
            J=P*free/1000+.5*m*(.2/60)**2
            # Average pin force over assumed stopping compliance under continuing push.
            f=P+1000*J/stop
            for d in [6,8]:
                # Transverse pin in two supports at effective 27.5 mm spacing.
                # Compare a concentrated mid-span load with zero groove credit.
                limits.append(dict(free_mm=free,push_N=force,stop_mm=stop,d_mm=d,kg=m,impact_J=J,mean_N=f,
                    mean_double_shear_MPa=f*2/(pi*d*d),mean_flexure_MPa=f*27.5/4*32/(pi*d**3),
                    strap_bearing_MPa=f/(12*d),portal_overturn_Nm=f*.304,
                    per_anchor_uplift_21mm_N=f*304/(2*21),release=0))
write('runback',limits)
for r in data:
    if r['variant']=='riser':print(r['case'],r['stud_stiffness'],r['post_set_mm'],r['foot_axial_mm'],r['with_050_distortion_mm'])
