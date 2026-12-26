# SPDX-License-Identifier: MIT
from common import *
from math import sqrt,pi
G=9.80665
def gate():
    # Original support rail, M6 interface, projected effects only.
    m=[]
    for r in data('joint'):
        a={k:float(v)for k,v in r.items()}
        u=1.5*a['kg_contact']*G
        torsion=(u*.118)
        q=a['vm_MPa']*20.1
        # flange compressive stress under Ø10 head on Ø6.6 bore
        f=a['direct_plus_N']
        m.append(dict(contact_kg=a['kg_contact'],active=a['active'],pre=a['pre_kN'],pry=a['pry'],toe=a['toe'],equiv_N=q,proof8_8=11600-q,proof12_9=19500-q,bearing_MPa=f/(pi*(10**2-6.6**2)/4),rail_flex_MPa=u*108*6/20**3,tau_solid_MPa=torsion*1000/(.208*20**3),key_force_at12mm=torsion/.012))
    save('foundation',m)
    d=[]
    for frac,mu,station in product([.20,.25,.31,.45,.7],[.35,.6,.8],['single','paired']):
        n=110*G*frac
        # Holding brake is not assumed available dynamically.
        req=1.5*(n*sqrt(2*.0675*.00635-.00635**2)+.055*.0675*110*G/4)
        d.append(dict(normal_fraction=frac,N=n,mu=mu,contact=station,wheel_requested=req,margin23_6=23.6-req,skid_before_requested=int(mu*n*.0675<req),traction_limit=mu*n*.0675,hold75_over_tread=75/(mu*n*.0675),yaw_if_one=mu*n*.236 if station=='single'else 0))
    save('corner',d)
    # Pairs may hold a slope only if their actual contact and position suffice.
    r=next(z for z in data('balance')if z['pose']=='park'and float(z['wheel'])==5 and float(z['bay'])==20)
    wt=float(r['total'])*G
    x=float(r['X'])+13;y=float(r['Y'])
    m=[]
    for mu,grade,force,off in product([.35,.6],[0,.01],[0,22.2,45],[-263,263]):
        yaw=force*off/1000
        ret=force+grade*wt
        for side in [-1,1]:
            demand=(ret+side*(yaw+grade*wt*y/1000)/.236)/2
            half=wt*(1+side*y/236)/2
            lost_moment=ret*side*.236-yaw-grade*wt*y/1000
            m.append(dict(mu=mu,grade=grade,contact_N=force,offset=off,side=side,both_sides_present_N=demand,other_on_same_side_lost_Nm=1.5*abs(demand)*.0675,
                available_at_quarter_N=mu*half*.5,unopposed_if_other_side_absent=lost_moment,requires_opposite=int(abs(lost_moment)>1e-5)))
    save('park',m)
    b=[]
    for lat,long in product([.1,.2,.35,.6],[.35,.45,.6]):
        # Four parallel rigid tires. In-place scrub comparison uses all slip laterally.
        yaw=lat*wt*.189
        t=yaw*.0675/(4*.236)
        b.append(dict(lateral=lat,longitudinal=long,M_drag=yaw,torque_per_tire=t,limit_all_contact=long*wt*.236,fraction_utilized=yaw/(long*wt*.236),incl_loss15=int(1.5*yaw>long*wt*.236)))
    save('turn',b)
    # Box support function, not a Boolean wall or door sweep.
    bbx=[(r['id'],list(map(float,r['bounds'].split())))for r in data('overview')]
    n=[]
    for a in [0,1,2,3,5,10,15,30,45,60,75,90]:
        h=sin(radians(a));k=cos(radians(a))
        lo,l=min((z[0]*h+z[1]*k,j)for j,z in bbx);hi,r=max((z[3]*h+z[4]*k,j)for j,z in bbx)
        n.append(dict(angle=a,minimum=lo,maximum=hi,left=l,right=r,span=hi-lo,symmetric_in_812_8=406.4-max(-lo,hi),ideal_centered_in_812_8=(812.8-hi+lo)/2))
    save('width',n)
    # Independently auditable power-island comparisons for EE46, real start profiles not homogeneous slices.
    log=[]
    for r in ee('outings'):
        n=int(r['rooms'])
        if n not in [8,12]:continue
        t=float(r['leg_min'])/60
        e=float(r['leg_Wh'])
        for token,nom,kg in [('N40',1920,11.1),('52-20',1040,5.8)]:
            log.append(dict(mode=r['mode'],hold=r['hold'],rooms=n,h_leg=t,scheduled=24//n,upper=token,bare_kg=kg,upper_dispatch=.6*nom,upper_required=e,upper_margin=.6*nom-e,max_allowable_traction_W=576/t,adverse_usable_traction_W=960*.65*.8/t))
    save('exchange',log)
def reach():
    # Rebuild the G44 mass ledger and add revised external arm fasteners and curved jaws.
    m=[r.copy()for r in g('arm_mass')if r['elbow']=='80' and r['estimate']=='adverse']
    for r in m:
        if r['id']=='elbow_cowl':r['mass_kg']=max(float(r['mass_kg']),1.27e-6*sum(float(i['mm3'])for i in g('cowl_palm')if i['id'].startswith('cuff')))
        if r['id']=='forearm_skin':
            r['mass_kg']=max(float(r['mass_kg']),.07795811+.00166928*4+.00578229*2)
            r['local_x']=169
    load=[(int(i['link']),float(i['mass_kg']),complex(float(i['local_x']),float(i['local_z'])))for i in m if int(i['link'])>=0]
    for q in g('cheek'):
        if q['id']!='adapter':load.append((2,float(q['mm3'])*1e-6*(1.27 if q['id']=='cheek'else 7.85),100 if q['id']=='cheek'else 50))
    fasteners=sum(float(r['kg'])for r in read((home/'input/adders.csv').read_bytes())if 'bezel_arm_M3' in r['id'])
    extra=[(1,fasteners,223),(2,.015,194)]
    rows=[]
    for mass in [.1,.25,.5]:
        for x,z,p in [(781,930,0)]+[(x,930,0)for x in range(420,781,5)]+[(x,843,-90)for x in range(320,571,5)]:
            a=joints(x,z,p,174)
            if a is None:continue
            tcp=complex(x,z);centers=pivot(a)
            terms=[]
            for j in range(3):
                w=centers[j];s=[((centers[i]+o*ph(a[i])-w),q) for i,q,o in load+extra if i>=j]+[(tcp-w,mass)]
                t=1.5*(G*abs(sum(k.real*q for k,q in s))+.30*sum(abs(k)*q for k,q in s))*.001
                terms.append(t)
            cur=[t/(101*.52*K)for t,K in zip(terms,[.096,.096,.05])]
            rows.append(dict(mass=mass,x=x,z=z,pitch=p,A=a[0],E=a[1]-a[0],W=a[2]-a[1],S_Nm=terms[0],E_Nm=terms[1],W_Nm=terms[2],S_A=cur[0],E_A=cur[1],W_A=cur[2],current_ok=int(all(v<=l for v,l in zip(cur,[5,5,2]))),torque_ok=int(all(v<=l for v,l in zip(terms,[30,30,5])))))
    save('reach',rows)
    for m in [.1,.25,.5]:
        print('level, including 15g',m,*[max([0]+[q['x']for q in rows if q['mass']==m and q['pitch']==0 and q[key]])for key in ['current_ok','torque_ok']])
if __name__=='__main__':gate();reach()
