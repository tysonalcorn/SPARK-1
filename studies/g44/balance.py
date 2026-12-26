# SPDX-License-Identifier: MIT
"""G44 amended mass boundary. Compare at equal upper, with no unearned component or energy credits."""
from core import *
from refined import tasks
def run():
    g=9.80665
    ledger=read((out/'arm_mass.csv').read_bytes())
    wet=read((out/'final_tasks.csv').read_bytes())
    old_rows=old('joint_parts')
    old_plan=0
    for r in old_rows:
        link=int(r['link'])
        if link<0 or r["part"]=="G23_palm":continue
        z=([S,E,W][link]+complex(float(r['local_x_mm']),float(r['local_z_mm']))*ph([-115,10,-76][link])).imag
        old_plan+=float(r['kg_reference'])*(z-300)*.001
    d=archive(content('EE43'))
    tab=read(d.read('hardware/electrical/ee43/results/l21-hermes.csv'))
    high=next(float(r['upper_moment_high_kgm'])for r in tab if r['pack']=='B60' and float(r['pack_z_mm'])==460 and float(r['other_kg'])==10 and float(r['load_kg'])==.5 and float(r['incremental_control_kg'])==0)
    logs=[];details=[]
    for estimate in ['planning','adverse']:
        arm=next(float(t['arm_total'])for t in wet if t['estimate']==estimate)
        w=[r for r in ledger if r['elbow']=='80'and r['estimate']==estimate and r['link']!='-1']
        points=[]
        for r in w:
            k=r['id']
            m=float(r['mass_kg'])
            z=complex(float(r['local_x']),float(r['local_z']))
            if k=='elbow_cowl':m=max(m,.065777)
            if k=='forearm_skin':m=max(m,.0962);z=169+0j
            points.append((int(r['link']),m,z))
        target=next(float(t['moving'])for t in wet if t['estimate']==estimate)
        points.append((2,target-sum(m for _,m,_ in points),100))
        assert points[-1][1]>.02
        tests=[('park',[-115,10,-76])]
        for k,i,x,z,p,lx,lz,dx,dz,m,F,down,yaw in tasks():
            if k in ['button','pull_down','bar','tray','dock10']and m!=.1 and m!=.25:
                a=joints(x+dx,z+dz,p,lx,lz)
                if a:tests.append((k+str(i),a))
        for name,a in tests:
            pivot_z=pivot(a)
            center=sum((pivot_z[i]+offset*ph(a[i]))*m for i,m,offset in points)
            delta=(center.imag-target*300)*.001-old_plan
            details.append(dict(estimate=estimate,name=name,new_mass=arm,point_x_mm=center.real/target,point_z_mm=center.imag/target,old_mobile_J=old_plan,change_J=delta))
        worst=max((r for r in details if r['estimate']==estimate),key=lambda t:t['change_J'])
        for pack,mass,heights in [('B60',12.5,[280.5,322.5,460]),('N40',11.1,[322.5,460])]:
            for Z in heights:
                upper=18.6920299-4.3629209+arm+10+.5+mass
                J=high-12.5*.160+mass*(Z-300)*.001+worst['change_J']
                for wheel,lower in [(0,60)]+list(product([3,5,7],[12,20,28])):
                    platform=wheel==0
                    model='Hermes' if platform else 'new'
                    gross=upper+(60 if platform else lower+wheel*4+5.3)
                    dj=-60*.197 if platform else -.2325*4*wheel-.095*lower-.2145*5.3
                    Zhi=300+1000*(J+dj)/gross
                    logs.append(dict(estimate=estimate,pack=pack,Z=Z,arm_worst=worst['name'],base=model,each=wheel,lower=lower,
                      full_kg=gross,Z_high=Zhi,excess_110=gross-110,excess_J_300=J+dj,available_each_at110=(110-upper-lower-5.3)/4 if wheel else '',
                      yaw310mm_30N=30*.310,receiver_bend_22=1.5*(upper*g*.05+22.2*.659),
                      base_intrusion=int(platform and Z<357+75)))
    save('reconcile',logs);save('pose_change',details)
    for r in logs:
        if r['pack']=='B60' and r['Z']==322.5 and r['each']in [0,5] and r['lower']in [60,20]:print(r)
    for z in [280.5,322.5,460]:
        q=[r for r in logs if r['pack']=='B60' and r['Z']==z and r['base']=='new']
        print(z,[(min(r[k]for r in q),max(r[k]for r in q))for k in ['full_kg','Z_high']])
if __name__=='__main__':run()
