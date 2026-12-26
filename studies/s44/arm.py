# SPDX-License-Identifier: MIT
"""Transfer G43 planar torque screens to the S44 mass ledger. No control implementation."""
import math,csv,itertools
from pathlib import Path
p=Path('masswork')
def get(n):return list(csv.DictReader(open(p/(n+'.csv'))))
def save(k,t):
    with open('results/'+k+'.csv','w')as f:
        w=csv.DictWriter(f,list(t[0])+['release'],lineterminator='\n')
        w.writeheader()
        for r in t:w.writerow({j:round(x,8) if isinstance(x,float)else x for j,x in r.items()}|dict(release=0))
def unit(a):return complex(math.cos(a),math.sin(a))
parts={r['part']:r for r in get('g43-link-map')}
movers=[]
for r in get('installed44'):
    k=r['id']
    if r['module']=='06-arm':g=int(parts[k.split('-',1)[1]]['link'])
    elif k.startswith(('bezel_arm','bezel_bar','trim_forearm')):g=1
    else:continue
    if g<0:continue
    pos=complex(float(r['ext_x'])-[-12.6,302.4,607.4][g],float(r['ext_z'])-930.)
    movers.append((k,g,pos,[float(r[a+'_g'])/1000 for a in ['low','mid','high']]))
S=-12.6+930j;T=[]
for kind in ('pull','pull_and_5N','button'):
    angle=[(i/2,1016)for i in range(37)]if kind!='button'else list(itertools.product(range(4),[1067,1219.2,1371.6]))
    for x0,z in angle:
        a=math.radians(x0);door=kind!='button'
        pos=complex(680-(49+735*math.sin(a))/math.cos(a),z)if door else complex(450+x0,z)
        w=pos-S-(115+17j if door else 136+32j)
        delta=math.acos((abs(w)**2-315**2-305**2)/(2*315*305))
        t=math.atan2(w.imag,w.real)-math.atan2(305*math.sin(delta),315+305*math.cos(delta))
        U=[unit(t),unit(t+delta),1]
        joint=[S,S+315*U[0],S+w]
        for j,(o,nom)in enumerate(zip(joint,[30,9.6,5])):
            for i,basis in enumerate(['low','mid','high']):
                gravity=sum(ms[i]*9.80665*((joint[g]+v*U[g])-o).real/1000 for k,g,v,ms in movers if g>=j)
                trim=sum(ms[i]*9.80665*((joint[g]+v*U[g])-o).real/1000 for k,g,v,ms in movers if g>=j and k.startswith(('bezel','trim')))
                arm=(math.cos(a)if door else 1)*abs((pos-o).imag)/1000
                extra=5*abs((pos-o).real)/1000 if kind=='pull_and_5N'else 0
                demand=1.5*(abs(gravity)+extra+(22.2 if door else 5)*arm)
                T.append(dict(task=kind,case=basis,deg_or_mm=x0,z=z,joint='SEW'[j],gravity=gravity,finish=trim,arm=arm,extra_Nm=extra,demand=demand,catalog=nom,exceed=int(demand>nom),max_horizontal_N=max(0,(nom/1.5-abs(gravity)-extra)/arm)if arm>0 else -1,max_arm_for_task_mm=1000*(nom/1.5-abs(gravity)-extra)/(22.2 if door else 5)))
save('arm',T)
summary=[]
for (task,case,joint)in itertools.product(['pull','pull_and_5N','button'],['low','mid','high'],'SEW'):
    q=[r for r in T if r['case']==case and r['task']==task and r['joint']==joint]
    w=max(q,key=lambda r:r['demand'])
    d=dict(task=task,case=case,joint=joint,poses=len(q),exceed=sum(r['exceed']for r in q),maximum=w['demand'],added_trim_1p5=1.5*w['finish'],worst=w['deg_or_mm'],catalog=w['catalog'],actual_lever_mm=w['arm']*1e3,permitted_lever_mm=w['max_arm_for_task_mm'],common_N=min(r['max_horizontal_N']for r in q if r['max_horizontal_N']>=0))
    summary.append(d)
save('task-gates',summary)

