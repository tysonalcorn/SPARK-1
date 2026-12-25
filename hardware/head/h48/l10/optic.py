"""Independent sightlines on registered CAD. Millimetres, degrees, no commands."""
from mount import *
from math import radians, cos, sin, tan, degrees, atan, hypot
from collections import Counter
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Dir, gp_Lin, gp_Pnt



from math import acos,atan2
ARM=['fold','ready','low','high']
LOAD=['empty','cube','tall']
STATES=[(k,t)for k in ARM for t in LOAD]
Q=D/'check'
L8=L9.parent/'l8'
TRIM={'Cover','Cap-70','Cap70'}


def vec(a):
    return np.array((cos(radians(a)),sin(radians(a))))


def moving(k):
    if k.endswith('_gauge_moving'):return 2 if k.startswith('G28_W')else 0
    groups=[('G28_U_channel','V25_','G28_S_out','G28_E_out'),
            ('G28_F_yoke','G28_E_case','G28_W_case','G28_E_gauge','G28_W_gauge'),
            ('G28_P_output','G28_W_out','G23_bridge','G23_palm','H27_finger')]
    return next((i for i,p in enumerate(groups)if k.startswith(p)),None)


def joints():
    root=np.array([-12.6,930])
    for label,target in zip(ARM,(None,(405,1067),(450,1067),(450,1371.6))):
        angles=[-115,10,-76]
        if target:
            dx,dz=np.subtract(target,[136,32])-root
            beta=acos((dx*dx+dz*dz-315**2-305**2)/(2*315*305))
            a=degrees(atan2(dz,dx)-atan2(305*sin(beta),315+305*cos(beta)))
            angles=[a,a+degrees(beta),0]
        elbow=root+315*vec(angles[0])
        wrist=elbow+305*vec(angles[1])
        if target:assert np.allclose(wrist+[136,32],target)
        yield label,np.array(angles),np.array([root,elbow,wrist])


def rays(objs,geom):
    ids=list(objs)
    b=np.array([geom[k] if k in geom else bb(objs[k])for k in ids])
    ready={}
    def test(origin,v,skip=(),low=.0001,high=2000.):
        p=np.array(origin)
        u=np.array(v,dtype=float)/np.linalg.norm(v)
        inv=1/np.where(abs(u)>1e-14,u,1e-14)
        d1=(b[:,:3]-.001-p)*inv
        d2=(b[:,3:]+.001-p)*inv
        mask=np.maximum(np.minimum(d1,d2).max(axis=1),low)<=np.minimum(np.maximum(d1,d2).min(axis=1),high)
        match=(1.e9,'.')
        pool=np.where(mask)[0]
        if not len(pool):return match
        order=np.minimum(d1[pool],d2[pool]).max(axis=1)
        line=gp_Lin(gp_Pnt(*origin),gp_Dir(*u))
        for j in np.argsort(order):
            if order[j]>match[0]:break
            i=pool[j]
            name=ids[i]
            if name in skip: continue
            if name not in ready:
                g=IntCurvesFace_ShapeIntersector()
                g.Load(objs[name].wrapped,1e-6)
                ready[name]=g
            g=ready[name]
            g.Perform(line,low,float(high))
            assert g.IsDone()
            if g.NbPnt():
                match=min(match,(min(g.WParameter(n+1)for n in range(g.NbPnt())),name))
        return match
    return test,b,ids


def spans(angles):
    output=[]
    for a in angles:
        if not output or a>output[-1][1]+1:output.append([a,a])
        else:output[-1][1]=a
    return ' '.join(str(a)if a==z else f'{a}-{z}'for a,z in output)


def run():
    old,items=read()
    assembly={k:q for k,q in (old|items).items() if k!='H9_GL_guard_PC' and not(k.startswith('G25_')and k.endswith(('_tool','_sweep')))}
    b={r['id']:np.fromstring(r['bounds_mm'],sep=' ')for r in rows(L8/'review/positions.csv')+rows(L9/'cad/register.csv')}
    for k,q in assembly.items():
        if k not in b:b[k]=np.array(bb(q))
    rotor={r['id']for r in rows(L8/'native/members.csv')if r['frame'] in ('P','R')}&assembly.keys()
    stationary={k:q for k,q in assembly.items()if moving(k) is None and k not in rotor|TRIM}
    boom={k:q for k,q in assembly.items()if moving(k)!=None}
    body,b0,i0=rays(stationary,b)
    cap=rays({k:items[k]for k in TRIM},b)[0]
    tower=np.array([b[k]for k in rotor])
    h=tower[:,2].min()
    r=np.hypot(np.maximum(abs(tower[:,0]),abs(tower[:,3])),np.maximum(abs(tower[:,1]),abs(tower[:,4]))).max()
    print('body, arm, yaw solids, min Z and radius',len(stationary),len(boom),len(rotor),h,r,flush=True)
    deck,owner=body([267,-221,550],np.array([0,0,-1]))
    assert owner=='TR_pan',(deck,owner)
    level=550-deck
    boxes={'cube':box(247,287,-241,-201,level,level+40),'tall':box(230,336,-198,-120,level,750)}
    extra={k:rays({k:v},{})[0]for k,v in boxes.items()}
    print('tray floor',level,flush=True)
    cases=[]
    for label,angles,ps in joints():
        if label=='fold':
            datum,axes=angles,ps
            temp=boom
        else:
            temp={}
            for k,q in boom.items():
                i=moving(k)
                x,z=axes[i]
                dx,dz=ps[i]-axes[i]
                temp[k]=q.rotate((x,0,z),(x,-1,z),angles[i]-datum[i]).translate((dx,0,dz))
        extra[label],ar,ai=rays(temp,b if label=='fold' else {})
        for k,q in list(boxes.items())+list(items.items()):
            t=bb(q)
            for sc,ids,bs in [(temp,ai,ar)]+([(stationary,i0,b0)]if k in boxes else []):
                mask=(np.minimum(bs[:,3:],t[3:])-np.maximum(bs[:,:3],t[:3])).min(axis=1)>1.e-4
                for i in np.flatnonzero(mask):
                    other=ids[i]
                    common=sum(s.Volume()for s in q.intersect(sc[other]).Solids())
                    cases.append(dict(state=label,feature=k,other=other,common=round(common,5)))
                    if common>1e-5:print('load interference',label,k,other,common,flush=True)
    emit(Q/'payload.csv',cases or [dict(state='all',feature='no bounding overlap',other='',common=0)])
    def sight(p,v,skip=(),lo=.0001,hi=2000,eye=False,laser=False):
        if not eye:
            end=p+hi*v/np.linalg.norm(v)
            assert max(p[2],end[2])<h or (v[0]>0 and p[0]+v[0]*(h-p[2])/max(1e-8,v[2])>r)
        fixed=body(p,v,skip,lo,hi)
        if laser or eye:fixed=min(fixed,cap(p,v,(),lo,hi))
        hi=min(hi,fixed[0])
        mask={k:fn(p,v,(),lo,hi)for k,fn in extra.items()}
        mask['empty']=(1e9,'.')
        return [min(fixed,mask[a],mask[l])[1]for a,l in STATES]
    logs=[];cones=[];gap=[]
    for mode,(dz,t)in enumerate([(0,0),(-2,-1.5),(-2,1.5),(2,-1.5),(2,1.5),(-6.9,-1.5),(11.7,1.5)]):
        masks={}
        for unit,(x,y,z)in CEN.items():
            p=np.array([x,y,z+29.8+dz])
            results=[]
            for a in range(360):
                paths=sight(p,np.r_[vec(a),tan(radians(t))],{'Laser'+unit},laser=True)
                results.append(paths)
                if mode==0:
                    logs.append(dict(scanner=unit,deg=a,**{u+'_'+v:hit for (u,v),hit in zip(STATES,paths)}))
            for n,(pose,load)in enumerate(STATES):
                blocked=[a for a,row in enumerate(results)if row[n]!='.']
                masks[unit,n]=set(blocked)
                cones.append(dict(sensor=unit,dz=dz,slope=t,arm=pose,load=load,blocked=len(blocked),angles=spans(blocked)))
        for n,(a,l)in enumerate(STATES):
            blind=sorted(masks['F',n]&masks['R',n])
            cones.append(dict(sensor='joint_direction',dz=dz,slope=t,arm=a,load=l,blocked=len(blind),angles=spans(blind)))
    emit(Q/'scanner.csv',logs)
    emit(Q/'cones.csv',cones)
    print('scanners done',flush=True)
    for radius in (350,400,500,1000,1500,2000):
        both=[]
        for a in range(360):
            target=radius*vec(a)+[-8,0]
            blind=[]
            for unit,(x,y,z)in CEN.items():
                p=np.array([x,y,z+29.8])
                v=np.r_[target-p[:2],0.]
                blind.append(np.array([hit!='.'for hit in sight(p,v,{'Laser'+unit},hi=np.linalg.norm(v),laser=True)]))
            both.append(blind[0]&blind[1])
        for n,(pose,load)in enumerate(STATES):
            shadow=np.flatnonzero(np.array(both)[:,n])
            gap.append(dict(radius=radius,arm=pose,load=load,misses=len(shadow),body_degrees=spans(shadow)))
    emit(Q/'blind.csv',gap)
    # Harder test. Conservative union of five tilted planes per scanner at each target.
    margins=[]
    for radius in (350,400,500,1000,1500,2000):
        both=[]
        for a in range(360):
            target=radius*vec(a)+[-8,0]
            blind=[]
            for unit,(x,y,z)in CEN.items():
                local=target-[x,y]
                anyhit=np.zeros(len(STATES),bool)
                for dz,t in [(0,0),(-2,-1.5),(-2,1.5),(2,-1.5),(2,1.5)]:
                    p=np.array([x,y,z+29.8+dz])
                    v=np.r_[local,np.linalg.norm(local)*tan(radians(t))]
                    anyhit|=np.array([hit!='.'for hit in sight(p,v,{'Laser'+unit},hi=np.linalg.norm(v),laser=True)])
                blind.append(anyhit)
            both.append(blind[0]&blind[1])
        for n,(pose,load)in enumerate(STATES):
            missed=np.flatnonzero(np.array(both)[:,n])
            margins.append(dict(radius=radius,arm=pose,load=load,misses=len(missed),body_degrees=spans(missed)))
    emit(Q/'challenge.csv',margins)
    print('poles done',flush=True)
    results=[]
    def count(paths):
        for (pose,load),channel in zip(STATES,zip(*paths)):
            tally=Counter(channel)
            clear=tally.pop('.',0)
            yield dict(arm=pose,load=load,total=len(channel),blocked=len(channel)-clear,
                       first=' '.join(f'{k}={n}'for k,n in sorted(tally.items())))
    for label,y,w in [('left',47.5,64),('right',-47.5,64),('rgb',-11.5,65),('projector',10,63)]:
        for x,margin in [(26,0),(26,3),(21.45,3)]:
            p=world([x,y,0])
            paths=[];closed=0
            for i in range(-16,17):
                for j in range(-9,10):
                    v=world((1,i/16*tan(radians((90+margin)/2)),j/9*tan(radians((w+margin)/2))),False)
                    if cap(p,v)[1]=='Cover':closed+=1
                    paths.append(sight(p,v,{'Depth'}))
            results.extend(dict(channel=label,pupil=x,extra=margin,cover_hits=closed,**row)for row in count(paths))
    emit(Q/'depth.csv',results)
    print('depth done',flush=True)
    results=[]
    for head in [0,90,180,270]:
        c,s=vec(head)
        def spin(x,y,z):
            return np.array((c*x-s*y,s*x+c*y,z))
        for yaw in [-10,0,10]:
            for tilt in [-10,0,10]:
                a,e=radians(yaw),radians(tilt)
                def turn(x,y,z):
                    u=x*cos(e)-z*sin(e)
                    return spin(u*cos(a)-y*sin(a),u*sin(a)+y*cos(a),x*sin(e)+z*cos(e))
                p=spin(137,0,1054.7)+turn(35.5,0,0)
                paths=[sight(p,turn(1,i/8*tan(radians(52.5)),j*9/64*tan(radians(52.5))),lo=80,eye=True)for i in range(-8,9)for j in range(-4,5)]
                results.extend(dict(heading=head,yaw=yaw,tilt=tilt,**row)for row in count(paths))
    emit(Q/'eye.csv',results)
    print('outer eye done',flush=True)


if __name__=='__main__':run()
