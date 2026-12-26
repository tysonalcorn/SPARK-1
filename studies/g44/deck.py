# SPDX-License-Identifier: MIT
"""Necessary support and braking conditions, no drive control."""
from core import *
def run():
    g=9.80665; pitch=.30/g; slope=.01
    mtab=read((out/'arm_mass.csv').read_bytes())
    arm=sum(float(r['mass_kg'])for r in mtab if r['elbow']=='80' and r['estimate']=='planning')
    # Upper dry + 10 kg allowance. Retain that ENTIRE allowance pending a line-by-line reconciliation.
    # Old arm removed, E80 plus provisional covers, hand, wiring and restraint added in full.
    upper=18.6920299-4.3629209+arm
    A=archive(content('EE43'));cmp=read(A.read('hardware/electrical/ee43/results/l21-hermes.csv'))
    B=archive(content('S43-L21'));q=read(B.read('manual-budget.csv'))
    high=next(float(r['upper_moment_high_kgm'])for r in cmp if r['pack']=='B60' and float(r['pack_z_mm'])==460 and float(r['other_kg'])==10 and float(r['load_kg'])==.5 and float(r['incremental_control_kg'])==0)
    assert abs(high-12.93238)<.0001 and any(abs(float(t['Zsystem'])-310.9387)<.001 for t in q)
    # Growth at a deliberately adverse 930, carried object retained in elevated and parked sensitivities.
    changes=[]
    for wheel,other,packZ,armJ in product([3,5,7],[12,20,28],[280.5,322.5,460],[0,.55,1.55]):
        delta=arm-4.3629209
        total=upper+10+.5+12.5+5.3+4*wheel+other
        moment=high+delta*.630+(packZ-460)*.0125+5.3*(.0855-.300)+4*wheel*(.0675-.300)+other*(.205-.3)+armJ
        changes.append(dict(wheel_each_kg=wheel,other_lower_kg=other,bay_z=packZ,arm_increment_kgm=armJ,partial_arm_kg=arm,
            gross_kg=total,high_cg_mm=300+moment*1000/total,margin_to110=110-total,
            same_lower_remaining_at110=110-total+4*wheel))
    save('weight',changes)
    cases=[];turn=[]
    for a,b,kg,h,x,y,skew,mu in product([.15,.166],[.236,.246],[85,100,110],[.36,.46],[0,.05],[-.05,0,.05],[-.04,0,.04],[.35,.6]):
        weight=g*kg
        # X positive forward. Z and outward acceleration increase longitudinal tipping.
        xf=x+h*(pitch+slope)
        R={(i,j):weight*((1+i*xf/a)*(1+j*y/b)/4+skew*i*j)for i,j in product([-1,1],repeat=2)}
        assert abs(sum(R.values())-weight)<1e-6 and min(R.values())>0
        assert abs(sum(i*a*f for (i,j),f in R.items())-xf*weight)<1e-5
        assert abs(sum(j*b*f for (i,j),f in R.items())-y*weight)<1e-5
        stop=kg*(.30+g*slope)
        # Ideal survivor allocation. One brake contact on either side may be lost, normal support retained.
        fbr={j:stop*(1+j*y/b)/2 for j in [-1,1]}
        criterion=max(1.5*fbr[j]/R[i,j] for i,j in R)
        # A brake saturating on a tire leaves an uncompensated yaw. Do not claim a stable stop.
        yaw=max(mu*R[i,j]*abs(j*b-y) for i,j in R)
        margin=a-xf;locked_tip=a-x-h*(mu+slope)
        for lip in [0,3,6.35]:
            r=.0675;d=lip/1000;p=math.sqrt(2*r*d-d*d)
            raw=max(R.values())*(p+.055*r);req=raw*1.5
            # Work-equivalent drawbar demand for two leading wheels is separate from torque at the leading hub.
            drag=.055*weight+p/(r-d)*sum(R[1,j] for j in [-1,1])
            cases.append(dict(a=a,b=b,kg=kg,h=h,x=x,y=y,warp=skew,mu=mu,lip=lip,low_N=min(R.values()),high_N=max(R.values()),needed_Nm=req,
                available_Nm=23.6,required_mu_shared=1.5*drag/weight,required_mu_single_fault=criterion,
                failed_side_target_Nm=max(fbr.values())*r*1.5,lock_tire_Nm=max(R.values())*r*mu,
                one_locked_yaw_Nm=yaw,tip_margin_mm=margin*1000,locked_tip_margin_mm=locked_tip*1000,
                ordinary_screen=int(margin>.02 and req<=23.6 and 1.5*drag<=mu*weight),
                ideal_one_lost=int(criterion<=mu)))
        for k in [.6,.8,1.]:
            # Necessary saturated scrub split for a rigid four-wheel pivot. No steering credit.
            req=mu*k*weight*a
            room=weight*mu*math.sqrt(max(0,1-k*k))*b
            turn.append(dict(a=a,b=b,kg=kg,h=h,x=x,y=y,warp=skew,mu=mu,lateral_fraction=k,needed_yaw_Nm=req,
                max_remaining_yaw_Nm=room,yaw_margin=room-req,possible=int(room>=req)))
    save('contact',cases);save('pivot',turn)
    for lip,mu in product([0,3,6.35],[.35,.6]):
        arr=[r for r in cases if r['lip']==lip and r['mu']==mu]
        print(lip,mu,len(arr),sum(i['ordinary_screen']for i in arr),sum(i['ideal_one_lost']for i in arr),*[round(max(i[k]for i in arr),3)for k in ['needed_Nm','lock_tire_Nm','one_locked_yaw_Nm','required_mu_shared']])
    print('weight',min(t['gross_kg']for t in changes),max(t['gross_kg']for t in changes))
if __name__=='__main__':run()
