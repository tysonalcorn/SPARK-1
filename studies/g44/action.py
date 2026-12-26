# SPDX-License-Identifier: MIT
"""Static arm pose witnesses with original cosmetic shell, detachable brake-gripper reserve and clearance fixtures."""
from core import *
import collections
def updated(v):
    q=read((out/'elbow.csv').read_bytes())
    part=dict(zip([r['id']for r in q],cq.Shape.importBrep(str(out/'elbow.brep')).Solids(),strict=True))
    def ring(ri,ro,y,h):
        return cy(0,y,0,ro,h).cut(cy(0,y-1,0,ri,h+2)).cut(box(38,y-1,-20,24,h+2,40))
    # Body-colored trim split at the forearm takeoff. No hidden structural fasteners assumed.
    for name,shape in [('cuff',ring(46.3,48.5,-313,88)),('cuff_line',ring(48.5,49.3,-307,4)),('cuff_trim',ring(48.5,49.3,-237,6))]:
        part[name]=move(shape,0,E,10);groups[name]=1
    for k in part:
        if k.startswith('G28_E_'):groups[k]=0 if '_out' in k else 1
    for k in list(v):
        if k.startswith(('G28_E_','G23_palm','H27_finger')):del v[k]
    v.update(part)
    return part
def palm(gap=42):
    # Keep the full braked dimensions. No supplier housing details are copied.
    z={'body':box(34,-277.5,-27.5,118,29,55)}
    for side,name in [(1,'hi'),(-1,'lo')]:
        y=gap/2 if side==1 else -gap/2-8
        finger=box(152,-276,y,42,26,8)
        # Open-ended relief for PLUS and MINUS X lead exits, 11 mm width.
        finger=finger.cut(box(164,-268.5,y-1,31,11,10))
        z[name]=finger
    return z
def pose(v,a,gap):
    h=palm(gap)
    m={k:transform(k,t,a) for k,t in v.items() if groups.get(k,-1)>=0}
    w=pivot(a)[2]
    for k,t in h.items():
        groups[k]=2
        m[k]=move(t,0,w,a[2])
    return m
def cases():
    yield 'park',[-115,10,-76],42
    for task,hinge,sign,angles in [('pull',680,-1,[0,6,12,18]),('push',450,1,[0,10,20,25,30])]:
        for a in angles:
            x=hinge+(sign*735*ph(a).imag-49)/ph(a).real
            yield task+str(a),joints(x,1016,0,174 if task=='pull' else 194,0 if task=='pull' else 12),22 if task=='pull'else 16
    for z in [1067,1219.2,1371.6]:
        yield 'button'+str(z),joints(453,z,0,194,12),16
    for i,(x,z) in enumerate([(265,516),(265,551),(265,601),(325,660),(385,730),(420,790),(475,836)]):
        yield 'tray'+str(i),joints(x,z,-90,174),32
    for i,(x,z) in enumerate([(150,495),(150,550),(150,620),(275,700),(420,780),(437,780),(445,780)]):
        yield 'usb'+str(i),joints(x,z,-90,174),38
def gauge(label):
    if label.startswith('tray'):
        dx,dz=[(265,516),(265,551),(265,601),(325,660),(385,730),(420,790),(475,836)][int(label[4:])]
        return {'ordinary':cq.Solid.makeCylinder(16,83,(dx,-263,dz-58))}
    if label.startswith('button'):
        z=float(label[6:])
        return {'button':cq.Solid.makeCylinder(12.5,9,(453,-272,z),(1,0,0)),'wall':box(462,-390,z-127,20,254,254)}
    if label.startswith('pull'):
        a=-float(label[4:])
        return {k:t.rotate((680,472,0),(680,472,1),a) for k,t in dict(leaf=box(680,-428,0,40,900,2100),lever=box(620,-358,1005,22,120,22),end=box(620,-358,1005,60,20,22)).items()}
    if label.startswith('push'):
        a=float(label[4:])
        return {k:t.rotate((450,472,0),(450,472,1),a) for k,t in dict(leaf=box(450,-428,0,40,900,2100),bar=box(401,-358,980,30,750,72)).items()}
    return {}
def check(v,writecad=True):
    result=[];witness=[]
    fixed={k:q for k,q in v.items()if groups.get(k,-1)<0}
    broad={k:dims(q)for k,q in fixed.items()}
    for label,a,gap in cases():
        if a is None:print('beyond',label);continue
        mobile=pose(v,a,gap);external=gauge(label)
        parts=mobile|external; bounds={k:dims(q)for k,q in parts.items()}
        trials=hits=0;cl=[]
        for k,t in parts.items():
            if k not in mobile and k!='ordinary':continue
            for m,w in (fixed|parts).items():
                if k==m or m in mobile and (k>m or groups[m]==groups.get(k,-1)):continue
                if k=='ordinary'and m not in fixed:continue
                if (m in fixed and not bb(bounds[k],broad[m])) or (m in parts and not bb(bounds[k],bounds[m])):continue
                # Ignore known original internal joint rotating interface pairs except replaced elbow, tested separately.
                if m in mobile and (k.startswith('G28_W_gauge')or m.startswith('G28_W_gauge')):continue
                if m=='G28_S_gauge' and groups.get(k)==0:continue
                if m in mobile and ('G28_E_gauge' in [m,k])and (m.startswith('G28_E_out') or k.startswith('G28_E_out')):continue
                if 'G28_E_gauge'in [m,k]and 'G28_U_channel' in [m,k]:continue
                trials+=1
                n=intersect(t,w)
                if n>1e-4:
                    hits+=1;cl.append(k+'~'+m)
                    witness.append(dict(pose=label,part=k,obstacle=m,overlap=n))
        result.append(dict(pose=label,shoulder=a[0],elbow=a[1]-a[0],wrist=a[2]-a[1],gap=gap,narrow=trials,hits=hits))
        print(label,trials,hits,' '.join(cl[:5]),flush=True)
        if writecad and label in ('park','button1371.6','tray0','usb0','pull0','push20'):
            keys=['G28_U_channel','G28_F_yoke','G28_W_gauge','G28_E_gauge','G28_P_output','G23_bridge','V25_prox_shell','V25_dist_shell','cuff','cuff_line','cuff_trim','body','hi','lo']
            track={'G28_S_gauge':v['G28_S_gauge']}|{k:mobile[k] for k in keys}|external
            if label=='tray0':track['TR_pan']=v['TR_pan']
            if label=='usb0':
                for k in ('S25_park_pin','S25_sleeve','S25_dummy','S25_tail'):track[k]=v[k]
            assembly('view_'+label,track)
    save('motion',result)
    if witness:save('conflicts',witness)
if __name__=='__main__':
    v=vehicle();parts=updated(v)
    assembly('cowl_palm',{k:t for k,t in parts.items() if 'cuff'in k}|{k:move(t,0,W,-76)for k,t in palm().items()})
    check(v)

