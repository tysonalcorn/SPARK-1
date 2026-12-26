# SPDX-License-Identifier: MIT
"""Endpoint and sampled force study. No instruction to a robot."""
from core import *
import collections
def cases():
    # family, index, X Z hand direction, tip coordinates, force vector magnitudes, object kg
    for n in range(37):
        a=n*.5
        x=680-(49+735*ph(a).imag)/ph(a).real
        for label,df in [('lever',0),('lever_plus_5',5)]:
            yield label,a,x,1016,0,174,0,22.2*ph(a).real,df,0
    for a in range(0,41):
        x=450+(735*ph(a).imag-49)/ph(a).real
        yield 'pushbar',a,x,1016,0,194,12,22.2*ph(a).real,0,0
    for z,i in product([1067,1219.2,1371.6],range(4)):
        yield 'button'+str(z),i,450+i,z,0,194,12,5,0,0
    # USB handle stays horizontal. The jaw slot is vertical. Carry from above, back out along X.
    for i,(x,z,fx) in enumerate([(150,495,0),(150,550,0),(150,620,0),(275,700,0),(420,780,0),(437,780,0),(445,780,10),(445,780,20),(437,780,0),(420,780,0)]):
        yield 'cable',i,x,z,-90,174,0,fx,0,.055
    for load in [.1,.25,.5]:
        for i,(x,z) in enumerate([(265,516),(265,551),(265,601),(325,660),(385,730),(420,790),(475,836)]):
            yield 'tray',i,x,z,-90,174,0,0,0,load
        yield 'level',0,781,930,0,174,0,0,0,load
def ledger():
    orig=old('joint_parts')
    motors={'G28_S_gauge':1.17,'G28_E_gauge':.8,'G28_W_gauge':.38}
    case=read((out/'elbow.csv').read_bytes())
    b=cq.Shape.importBrep(str(out/'elbow.brep')).Solids()
    c={r['id']:q for r,q in zip(case,b,strict=True)}
    for selected in ['70','80','Z80']:
        # Gauge geometry remains unapproved for ZeroErr. Use 80 mechanical carrier proxy including fasteners.
        for variant in ['planning','adverse']:
            entries=[]
            def add(k,i,m,x,z=0):
                entries.append(dict(elbow=selected,estimate=variant,id=k,link=i,mass_kg=m,local_x=x,local_z=z))
            for r in orig:
                k=r['part'];i=int(r['link'])
                if k.startswith(('G23_palm','H27_finger')):continue
                if selected!='70' and (k.startswith('G28_E_')or k in c):continue
                add(k,i,float(r['kg_reference']),float(r['local_x_mm']),float(r['local_z_mm']))
            if selected!='70':
                for k,q in c.items():
                    i=1 if k.startswith(('G28_F_yoke','G28_E_case','G28_E_gauge'))else 0
                    ctr=q.Center()
                    p=(complex(ctr.x,ctr.z)-[S,E][i])/ph([-115,10][i])
                    kg=q.Volume()*1e-6*(2.7 if k in ['G28_F_yoke','G28_U_channel']else 1.2 if 'shell'in k else 7.85)
                    if k=='G28_E_gauge':kg=1.17 if selected=='80'else 1.25;p=0j
                    add(k,i,kg,p.real,p.imag)
            extra=variant=='adverse'
            for k,i,w,x in [('upper_wires',0,.10,157.5),('fore_wires',1,.09,152.5),('wrist_plug',2,.04,40),('wrist_sensor_plate',2,.09,34),('palm_jaws',2,.055,173),('elbow_cowl',0,.05,315),('forearm_skin',1,.09,153),('retention_allowance',0,.18,305)]:
                add(k,i,w*(1.5 if extra else 1),x)
            add('PGE_50_26_unconfirmed_brake',2,.55 if extra else .4,93)
            for v in entries:yield v

def run():
    rows=list(ledger());save('arm_mass',rows)
    offers=[];summary=[];rot=[]
    for motor,estimate,u in product(['70','80','Z80'],['planning','adverse'],[315,335,350]):
        f=620-u
        sub=[r for r in rows if r['elbow']==motor and r['estimate']==estimate]
        mass=sum(r['mass_kg']for r in sub)
        package=sum(r['mass_kg']for r in sub if r['link']==2)
        # Reassign moving centroids by fractional link length for alternate split hypotheses.
        links=[(i,sum(r['mass_kg']for r in sub if r['link']==i),sum(r['mass_kg']*complex(r['local_x']*[u/315,f/305,1][i],r['local_z'])for r in sub if r['link']==i)) for i in range(3)]
        extra=estimate=='adverse'
        for task,tag,x,z,theta,cx,cz,fx,fz,obj in cases():
            a=joints(x,z,theta,cx,cz,u,f)
            if motor=='80'and not extra:
                rot.append(dict(task=task,idx=tag,x=x,z=z,obj=obj,upper=u,solved=int(a!=None),shoulder=a[0] if a else '',relative_E=a[1]-a[0] if a else '',relative_W=a[2]-a[1] if a else ''))
            if a is None:continue
            q=pivot(a,u,f);tcp=complex(x,z)
            assert abs(q[2]+complex(cx,cz)*ph(a[2])-tcp)<1e-5
            lever=task.startswith('lever')
            for j,(center,rated) in enumerate(zip(q,[30,{'70':9.6,'80':30,'Z80':31}[motor],5])):
                first=sum(((q[i]-center)*m+d*ph(a[i]))for i,m,d in links if i>=j)
                normal=fx*abs(tcp.imag-center.imag)/1000
                cross=fz*abs(tcp.real-center.real)/1000
                gravity=9.80665*(first.real+obj*(tcp-center).real)/1000
                # Cable force in an arbitrary adverse direction at the hand. Add USB handle offset.
                cable=(3 if extra else 1)*abs(tcp-center)/1000 if task=='cable' else 0
                holding=abs(gravity)+normal+cross+cable
                # 0.30 m/s² transverse whole-arm translation stress. No contact travel.
                inertia=.30*(abs(first)+obj*abs(tcp-center))/1000 if task in ['tray','level'] else 0
                ratio=1.5*(holding+inertia)/rated
                offers.append(dict(motor=motor,estimate=estimate,upper=u,arm_kg=mass,hand_kg=package,task=task,idx=tag,obj=obj,joint='SEW'[j],horizontal_N=fx,vertical_N=fz,gravity=gravity,normal=normal,extra=cross,cable=cable,inertia=inertia,screen_Nm=1.5*(holding+inertia),reference_Nm=rated,ratio=ratio,over=int(ratio>1)))
    F=collections.defaultdict(list)
    for r in offers:F[(r['motor'],r['estimate'],r['upper'],r['task'],r['obj'],r['joint'])].append(r)
    for t,a in F.items():
        r=max(a,key=lambda q:q['screen_Nm'])
        sumrow={k:r[k]for k in ['motor','estimate','upper','arm_kg','hand_kg','task','obj','joint','idx','screen_Nm','reference_Nm','ratio']}
        summary.append(sumrow|dict(poses=len(a),over=sum(y['over']for y in a)))
    save('pose',rot);save('loads',offers);save('governing',summary)
    for motor in ['70','80','Z80']:
        for task in ['lever_plus_5','pushbar','button1371.6','cable','tray','level']:
            a=[r for r in summary if r['motor']==motor and r['upper']==315 and r['estimate']=='planning'and r['task']==task and (task not in ['tray','level']or r['obj']==.5)]
            print(motor,task,round(a[0]['arm_kg'],3),[round(r['screen_Nm'],3)for r in a],sum(r['over']for r in a))
if __name__=='__main__':run()
