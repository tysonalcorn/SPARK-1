# SPDX-License-Identifier: MIT
"""Updated task loads including S44 trim, finger insert, contact eccentricity and loss-of-support demand."""
from core import *
from collections import defaultdict
g=9.80665
def tasks():
    for i in range(37):
        a=i*.5
        x=680-(49+735*ph(a).imag)/ph(a).real
        for k,fy in [('pull',0),('pull_down',5),('harder',10)]:
            yield k,a,x,1016,0,174,0,0,0,0,22.2,fy,a
    for a in range(0,31):
        x=450+(735*ph(a).imag-49-13*ph(a).imag)/ph(a).real
        yield 'bar',a,x,1016,0,194,12,0,0,0,22.2,0,a
    for z in [1067,1219.2,1371.6]:
        yield 'button',z,453,z,0,194,12,0,0,0,5,0,0
    for kg in [.1,.25,.5]:
        for n,(x,z) in enumerate([(265,516),(265,551),(265,601),(325,660),(385,730),(420,790),(475,836)]):
            yield 'tray',n,x,z,-90,174,0,0,7,kg,0,0,0
        yield 'level',0,781,930,0,174,0,0,0,kg,0,0,0
    for r in read((out/'dock.csv').read_bytes()):
        if r['gap']!='30' or r['lift']!='0':continue
        x,z=map(float,(r['x'],r['z']))
        for F in ([0,10,20]if x==445 else [0]):
            yield 'dock'+str(F),int(r['pose'].split('_')[0]),x+25,z,-90,174,0,-38,30,.085,F,0,0

def run():
    ledger=read((out/'arm_mass.csv').read_bytes())
    q=[];summary=defaultdict(list);allrows=[];fails=[]
    for estimate in ['planning','adverse']:
        adverse=estimate=='adverse'
        sub=[r.copy() for r in ledger if r['elbow']=='80'and r['estimate']==estimate]
        # count updated cosmetic layers once. Include two physically separate backup restraints only as mass sensitivity.
        shroud=sum(float(i['mm3']) for i in read((out/'cowl_palm.csv').read_bytes())if i['id'].startswith('cuff'))*1.27e-6
        trim=(77.95811+4*1.66928+2*5.78229)*.001
        for r in sub:
            if r['id']=='elbow_cowl':r['mass_kg']=max(shroud,float(r['mass_kg']))
            if r['id']=='forearm_skin':
                r['mass_kg']=max(trim,float(r['mass_kg']))
                r['local_x']=169
        # Keep the 90 g sensor allowance including 14 g adapter, add full cheek and flush hardware separately.
        for r in read((out/'cheek.csv').read_bytes()):
            if r['id']=='adapter':continue
            sub.append(dict(link=2,local_x=100 if r['id']=='cheek' else 50,local_z=0,
                         mass_kg=float(r['mm3'])*1e-6*(1.27 if r['id']=='cheek' else 7.85)))
        total=sum(float(i['mass_kg']) for i in sub)
        load=[(int(i['link']),float(i['mass_kg']),complex(float(i['local_x']),float(i['local_z'])))for i in sub if i['link']!='-1']
        kg=sum(t[1]for t in load)
        for task,n,x,z,ang,d,e,dx,dz,payload,force,down,yaw in tasks():
            a=joints(x+dx,z+dz,ang,d,e)
            if a is None:
                fails.append(dict(task=task,n=n,estimate=estimate))
                continue
            tcp=complex(x,z)
            centers=pivot(a)
            cable=(3 if adverse else 1) if task.startswith('dock') else 0
            # 85 g handle, dummy, local tail at maximum extent, 55g previous allowance plus 30g adapter.
            delta=.3 if task in ('tray','level') else 0
            for j,ref in enumerate([30,30,5]):
                P=centers[j]
                F=force*ph(yaw)
                v=abs((tcp-P).imag)*F.real+abs((tcp-P).real)*down
                first=sum((centers[i]+offset*ph(a[i])-P)*m for i,m,offset in load if i>=j)
                obj=tcp-P
                downstream=sum(m for i,m,_ in load if i>=j)+payload
                grav=g*abs(first.real+payload*obj.real)/1000
                rad=sum(abs(centers[i]+offset*ph(a[i])-P)*m for i,m,offset in load if i>=j)+abs(obj)*payload
                screen=1.5*(grav+.001*(v+cable*abs(obj)+delta*rad))
                shearmag=1.5*(hypot(force,down)+downstream*(g+delta)+cable)
                sf=1.5*(abs(F.imag)*abs(obj)*.001)+shearmag*.075
                drop=1.5*grav*6
                y=dict(estimate=estimate,arm_total=total,moving=kg,task=task,n=n,payload=payload,joint='SEW'[j],
                       gravity=grav,contact=v*.001,cable_N=cable,demand=screen,reference=ref,over=int(screen>ref),
                       contact_Y_N=F.imag,station_force_bound=shearmag,offaxis_75mm_Nm=sf,arrest_5plus1_Nm=drop)
                q.append(y)
                summary[(estimate,task,payload,y['joint'])].append(y)
    for (estimate,task,payload,j),t in summary.items():
        r=max(t,key=lambda i:i['demand'])
        allrows.append(dict(estimate=estimate,task=task,kg=payload,joint=j,max_Nm=r['demand'],ref=r['reference'],n=r['n'],over=sum(v['over']for v in t),poses=len(t),
                     peak_F=max(v['station_force_bound']for v in t),offset75_Nm=max(v['offaxis_75mm_Nm']for v in t),arrest=max(v['arrest_5plus1_Nm']for v in t)))
    save('final_tasks',q);save('task_peak',allrows)
    if fails:save('beyond',fails)
    # Conservative frame screening on two and all bolt participation, pseudo-static reaction.
    jnt=[]
    for key,n,h,r,ratio in [('S_case',12,6,37,0),('E_case',12,6,37,1),('E_out',16,5,27,1)]:
        c=[v for v in allrows if v['joint']=='SEW'[ratio]]
        F=max(r0['peak_F']for r0 in c);tilt=max(r0['offset75_Nm']for r0 in c)
        for action,M in [('task',max(r0['max_Nm']for r0 in c)),('fall',max(r0['arrest']for r0 in c))]:
            for count,mult in [(n,1),(2,2)]:
                # Perfect circle equal share vs two diametrically opposite bolts and prying x2.
                shear=F/count+M*1000/(r*count)
                uplift=(2 if count>2 else 1)*tilt*1000/(r*count)*mult
                jnt.append(dict(interface=key,screen=action,active=count,pry=mult,moment=M,shear_N=shear,uplift_N=uplift,
                    vm_external_MPa=hypot(uplift,shear*math.sqrt(3))/5.03,engage=h,thread_avg_MPa=uplift/(math.pi*2.46*h*.5)))
    save('connection',jnt)
    jaws=[]
    for event,f,m in [('tray',0,.5),('pull',22.2,.0),('pull_plus5',hypot(22.2,5),0),('cable10',10,.085),('cable20',20,.085)]:
        for mu,per in product([.25,.4,.6],[15,30,50]):
            need=1.5*hypot(f,m*g)
            jaws.append(dict(event=event,mu=mu,N_per=per,need=need,friction=2*per*mu,min_per=need/(2*mu),
                scalar=int(2*per*mu>=need),pad_M_Nm=per*.042))
    save('grip',jaws)
    for e in ['planning','adverse']:
        print(e,[(i['arm_total'],i['moving']) for i in q if i['estimate']==e][:1])
        for task in ['pull_down','harder','bar','button','tray','level','dock10','dock20']:
            t=[i for i in allrows if i['estimate']==e and i['task']==task and (task not in ('tray','level')or i['kg']==.5)]
            print(task,[round(i['max_Nm'],3)for i in t],sum(i['over']for i in t))
if __name__=='__main__':run()
