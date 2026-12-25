"""G37. Screen two mutually exclusive power architectures and actual parked route."""
from pathlib import Path
from math import sin,cos,radians,pi,sqrt,hypot
from itertools import product
import csv,sys,hashlib
s,e,o=map(Path,sys.argv[1:])
def read(p,h):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h,p
    return list(csv.DictReader(p.read_text().splitlines()))
def emit(k,rows):
    with (o/(k+'.csv')).open('w',newline='')as dest:
        w=csv.DictWriter(dest,list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:round(v,7)if isinstance(v,float)else v for k,v in r.items()})
s35=read(s/'contact-drive.csv','f008a99162d0886926764c5c99885d518ac7edce907e279db993ced51f8a89c1')
a=[(r['case'],float(r['kg']),float(r['y_mm']))for r in s35 if float(r['y_mm'])==50. and r['model']=='WD140'and float(r['share'])==.5 and float(r['lip_mm'])==3]
basis=read(e/'basis.csv','9e1173fc294b2a4199e89e3465dac8bce35e20ffa2ec0a123003639b65f4d965')
mass=read(e/'mass.csv','f6fb67b68f50756d9749151d56a28358ce09a5bdbd9ae3e663721af8b57b7bfc')
b=[]
for r in basis:
    idx=r['G35_row0']
    gross=float(next(m['kg'] for m in mass if m['id']==idx and m['pack']=='N20'))
    baseline=float(r['ref_kg'])
    y=(abs(float(r['ref_y']))*baseline+(gross-baseline-.0417953)*120+.0417953*60)/gross
    b.append((idx,gross,y))
assert len(a)==len(b)==48
ratio=7360/247
R=.07
g=9.80665
speed=.060
# Avoid false precision in available torque. Take lower of brochure torque
# and ideal Kt transformed via an explicit hypothetical 85% gear efficiency.
upper=116+1.3/.85+5+15*.04*5/.85
nonmotor=(upper+20+55)/.90+9
drag=.055
loads=[]
screen=[]
for name,selection,kt,I in [('S35_A30_24',a,.099,10.2),('EE35_N20_48',b,.167,7.6)]:
    for delta,f,h in product([0,4,8],[.5,.7,.9],[0.,.003,.00635]):
        cases=[]
        for idx,old,offset in selection:
            m=old+delta
            y=(offset*old+delta*120)/m
            vertical=m*g*f
            H=vertical*(1+y/(238*f+171*(1-f)))/2
            L=vertical-H
            assert L>0
            b0=R-h
            arm=sqrt(R*R-b0*b0)
            mu=(arm+drag*b0/f)/(b0-drag*arm/f)
            local=1.5*H*(arm+drag*R)
            HH,LL=[1.5*z*(arm+drag*R/f)for z in (H,L)]
            single=1.5*(H*arm+drag*R*m*g)
            cap=min(34,ratio*kt*I*.85)
            ih,il=[z/(ratio*kt*.85)for z in (HH,LL)]
            mech=(HH+LL)*speed/b0
            # Assume 90% inverter for geared mechanical demand only. The
            # effective copper coefficient is then a DC-side allowance.
            req0=mech/(.85*.90)
            Rsum=3*(ih**2+il**2)
            allowed=85 if name.endswith('24')else 385-nonmotor
            # Illustrative 0.20 ohm hot effective phase resistance. Unmeasured.
            total=req0+.20*Rsum
            ref=85*m/64.33761744
            budget=min(allowed,ref)
            q=dict(version=name,increment_kg=delta,share=f,lip_mm=h*1000,case=idx,kg=m,offset_mm=y,
                high_N=H,light_N=L,rpm=60*speed/(2*pi*b0),local_Nm=local,pair_Nm=HH,all_drag_one_Nm=single,
                pitch_mu=mu,kt_bound_Nm=cap,margin_Nm=cap-HH,asym_margin_Nm=cap-single,
                high_Arms=ih,light_Arms=il,mech_W=mech,electric_020_W=total,prior_roll_W=ref,
                headroom_020_W=budget-total,phase_equiv_max_ohm=(budget-req0)/Rsum,release=0)
            loads.append(q);cases.append(q)
        peak=max(cases,key=lambda r:r['pair_Nm'])
        screen.append({k:peak[k]for k in ['version','increment_kg','share','lip_mm','case','kg','high_N','light_N',
            'pair_Nm','all_drag_one_Nm','kt_bound_Nm','high_Arms','pitch_mu','rpm','prior_roll_W']}|
              dict(trials=len(cases),meets_proxy=sum(r['margin_Nm']>=0 for r in cases),
              asymmetric_meets=sum(r['asym_margin_Nm']>=0 for r in cases),worst_margin_Nm=min(r['margin_Nm']for r in cases),
              worst_electric_W=max(r['electric_020_W']for r in cases),effective_R_limit=min(r['phase_equiv_max_ohm']for r in cases),
              release=0))
emit('steps',loads)
emit('drive',screen)
# Differential failure static line limits. No credit for structurally upstream
# brake if reduction fails. Stop load combines crawl deceleration, 2% grade,
# and a separate 22.2 N comparison (not a code limit for fire doors).
stop=[]
for f in [.5,.7,.9]:
    for mu in [.35,.55,.8]:
        for obstacle,acc,label in [(0,.3,'stop'),(22.2,0,'contact'),(22.2,.3,'unexpected')]:
            case=[r for r in loads if r['version'].endswith('48')and r['share']==f and r['lip_mm']==0]
            for side in ['light','high']:
                rows=[]
                for r in case:
                    X=r['kg']*(acc+.02*g)+obstacle
                    normal=r[side+'_N']
                    lever=.238+r['offset_mm']/1000
                    rows.append((mu*normal-X,X*R,X*lever+obstacle*.31,mu*normal*R))
                stop.append(dict(share=f,mu=mu,state=label,remaining_side=side,cases=len(rows),worst_longitudinal_N=min(x[0]for x in rows),
                  max_needed_Nm=max(x[1]for x in rows),opposing_yaw_required_Nm=max(x[2]for x in rows),
                  min_adhesion_Nm=min(x[3]for x in rows),rated90_over_tire=sum(x[3]<90 for x in rows),
                  nominal30_over_tire=sum(x[3]<ratio for x in rows),release=0))
emit('arrest',stop)
mount=[]
for r in [max(loads,key=lambda r:r['pair_Nm'])]:
    for moment in [r['pair_Nm'],34,90,103]:
        V=r['high_N']*1.5
        T=moment/.07
        # Bound a rigid circular and rectangular bolt group with no friction
        # credit, no preload credit and conservative signs. Apply contact at floor.
        for group,n,u,lever,As in [('flange',5,52,37,20.1),('chassis',4,hypot(37,13),109,58)]:
            ht=70 if n==5 else 179
            torsion=T*ht
            shear=hypot(V,T)/n+torsion/(n*u)
            if n==5:
                tension=2*lever*hypot(V,T)/(n*u)
            else:
                tension=lever*(V/(4*13)+T/(4*37))
            mount.append(dict(interface=group,limit_Nm=moment,vertical_N=V,contact_N=T,lever_mm=lever,
                    shear_N=shear,tension_N=tension,ideal_equiv_MPa=hypot(tension,sqrt(3)*shear)/As,
                    req_friction_preload_per_bolt_N=shear/.15,release=0))
emit('mount',mount)
# Recompute the nominal folding/stowed gate clearance using all S35/L11
# bounding corners. Original wheel bays are narrower than limiting body.
scene=read(s/'sensor-state.csv','a02a61705d3e9e66e060ee64829bb34952267a16bd97d71c9d63d472dcd7e1e4')
bounds=[(r['id'],list(map(float,r['bounds'].split()))) for r in scene]
corners=[(x+8,y,k)for k,t in bounds for x in t[::3]for y in t[1::3]]
span=max(x for x,y,k in corners)-min(x for x,y,k in corners)
assert span==630
door=[]
for width,angle in [(900,d)for d in range(85,91)]+[(815,90),(915,90)]:
    for yaw in [-5,-2,0,2,5]:
        line=[(x*sin(radians(yaw))+y*cos(radians(yaw)),k)for x,y,k in corners]
        yc=-18.15 if width==900 else 31.85
        extra=900*cos(radians(angle))+100*sin(radians(angle))if width==900 else 0
        l0,k0=min(line);l1,k1=max(line)
        right=yc+l0+width/2
        left=width/2-extra-yc-l1
        door.append(dict(opening=width,angle_deg=angle,yaw=yaw,span_mm=span,right=right,left=left,
                 spare_mm=min(right,left)-50,right_part=k0,left_part=k1,release=0))
emit('door',door)
# EE35 already accounts for crossings. Preserve each alternative as its
# own scenario. Do not add G36 roll time to any of them.
routes=read(e/'routes.csv','8dda8aeb42fde9dfb2d1ab717724a7449fe14b20669011931dc13110b1d9b0b5')
tab={}
for r in routes:
    if r['pack']!='N20' or r['OCV_V']!='46' or r['high_frac']!='0':continue
    tab.setdefault((r['mission'],r['addition']),[]).append(float(r['margin_Wh']))
emit('circulation',[dict(plan=k[0],scenario=k[1],cases=len(v),existing_EE35_min_Wh=min(v),
    existing_EE35_negative=sum(x<0 for x in v),door_only_s=(2*hypot(900,100)+span+100)/60,
    elevator_only_s=(span+100)/60,added_here_s=0,release=0) for k,v in tab.items()])
for r in screen:
    if r['share']==.9 and r['lip_mm']>6:print(r['version'],r['increment_kg'],r['pair_Nm'],r['all_drag_one_Nm'],r['meets_proxy'])
