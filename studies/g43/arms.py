# SPDX-License-Identifier: MIT
"""Static reactions from original S30 centers and R46 mass proxies. No trajectory control."""
from common import *
from hermes import data,EXTRA
from math import radians,hypot,cos,sin,acos,atan2
from itertools import product
def run(src,out):
    import cadquery as cq
    model=read(get(src,'parts.csv'))
    bodies=cq.Shape.importBrep(io.BytesIO(member(src,'assembly.zip','assembly.brep'))).Solids()
    solids={r['id']:s for r,s in zip(model,bodies,strict=True)if r['module']=='06-arm'}
    mass={r['id']:float(r['mass_kg'])for r in data(src,next(iter(EXTRA)),'moments')if r['group']=='arm'}
    assert len(mass)==129 and solids.keys()-mass.keys()=={'G23_palm'}
    def axis(n):
        b=solids['G28_'+n+'_gauge'].BoundingBox()
        return complex((b.xmin+b.xmax)/2,(b.zmin+b.zmax)/2)
    S,E,W=axes=[axis(n)for n in 'SEW']
    assert abs(S-complex(-12.6,930))<1e-4 and abs(abs(E-S)-315)<1e-4 and abs(abs(W-E)-305)<1e-4
    def unit(a):return complex(cos(a),sin(a))
    rest=[unit(radians(a)) for a in (-115,10,-76)]
    def group(k):
        if k.startswith(('G28_U_channel','V25_','G28_S_out','G28_E_out')):return 0
        if k.startswith(('G28_F_yoke','G28_E_case','G28_W_case','G28_E_gauge','G28_W_gauge')):return 1
        if k.startswith(('G28_P_output','G28_W_out','G23_bridge','H27_finger','G23_palm')):return 2
        return -1
    check=[];links=[]
    for k,b in solids.items():
        a=group(k)
        c=b.Center()
        p=complex(c.x,c.z)
        if k.endswith('_gauge'):p=axis(k[4])
        local=(p-axes[a])/rest[a] if a>=0 else 0j
        check.append(dict(part=k,link=a,kg_reference=mass.get(k,'TBD'),local_x_mm=local.real,local_z_mm=local.imag))
        if a>=0:links.append((a,local,mass.get(k,0),k))
    write(out,'joint_parts',check)
    def solve(t):
        w=t-S
        d=acos((abs(w)**2-315**2-305**2)/(2*315*305))
        a=atan2(w.imag,w.real)-atan2(305*sin(d),315+305*cos(d))
        return [unit(a),unit(a+d),1+0j]
    examples=[]
    for i in range(37):
        a=radians(i/2)
        c=complex(680-(49+735*sin(a))/cos(a),1016)
        w=c-complex(115,17)
        for task,down in [('pull',0),('pull_plus_vertical',5)]:
            examples.append((task,i/2,solve(w),c,22.2,cos(a),down,0))
    for z,travel in product([1067,1219.2,1371.6],[0,1,2,3]):
        c=complex(450+travel,z)
        examples.append(('button',travel,solve(c-complex(136,32)),c,5,1,0,0))
    for kg in [.1,.25,.5]:
        examples.append(('extended',0,[1+0j]*3,S+735,0,1,0,kg))
    output=[]
    for task,tag,rot,c,force,proj,down,obj in examples:
        e=S+315*rot[0];w=e+305*rot[1]
        q=[S,e,w]
        if task.startswith('pull'):assert abs(c-w-complex(115,17))<1e-6
        elif task=='button':assert abs(c-w-complex(136,32))<1e-6
        for hand in [0,.25,.5]:
            for j,(p,rated) in enumerate(zip(q,[30,9.6,5])):
                # Include only child mass. The elbow and wrist actuators are centered on their own axes.
                gravity=sum((m if k!='G23_palm' else hand)*9.80665*(q[a]+loc*rot[a]-p).real/1000 for a,loc,m,k in links if a>=j)
                load=obj*9.80665*(c-p).real/1000
                normal=proj*abs(c.imag-p.imag)/1000
                extra=down*abs(c.real-p.real)/1000
                base=abs(gravity+load)+extra
                margin=rated-1.5*(base+force*normal)
                output.append(dict(task=task,angle_deg_or_stroke_mm=tag,z_mm=c.imag,x_mm=c.real,
                    missing_gripper_kg=hand,payload_kg=obj,joint='SEW'[j],x_joint=p.real,z_joint=p.imag,
                    gravity_Nm=gravity,object_Nm=load,vertical_contact_Nm=extra,normal_Nm=force*normal,
                    demand_1p5_Nm=rated-margin,catalog_at_2000rpm_Nm=rated,residual_Nm=margin,
                    normal_limit_N_at_catalog=max(0,(rated/1.5-base)/normal) if normal>1e-6 else 'axial',
                    exceeds=int(margin<0)))
    write(out,'joint_demand',output)
    print('parked axes',axes)
    for task in ['button','pull','pull_plus_vertical','extended']:
        for h in [0,.25,.5]:
            arr=[r for r in output if r['task']==task and r['missing_gripper_kg']==h and (task!='extended' or r['payload_kg']==.5)]
            vals=[max(r['demand_1p5_Nm']for r in arr if r['joint']==j)for j in 'SEW']
            print(task,h,[round(v,3)for v in vals],min((float(r['normal_limit_N_at_catalog']),r['joint'])for r in arr if r['normal_limit_N_at_catalog']!='axial') if task!='extended' else '',sum(r['exceeds']for r in arr),'/',len(arr))
if __name__=='__main__':run(*sys.argv[1:])
