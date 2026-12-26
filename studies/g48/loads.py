# SPDX-License-Identifier: MIT
"""Reconcile moments, statics, lip torque, stop controllability and captured backup. No operational control."""
from core import *
import numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull
g=9.80665
R=.0675
sxy=list(product([-1,1],repeat=2))
def vector(r):
    m=float(r['kg'])
    return m*np.array([1]+[float(r[k])for k in 'xyz'])
def boxvec(r):
    a=np.fromstring(r['aabb'],sep=' ')
    return np.r_[1,(a[:3]+a[3:])/2]*float(r['kg'])
def unpack(u):
    return dict(kg=u[0],**dict(zip('xyz',u[1:]/u[0])))
def ledger():
    R=data('hardware_mass')+data('cover_mass')
    def V(k):return sum(map(vector,k))
    oldside=V(old('pod_kg'))
    newside=V(R)
    shaft=V(data('pin_mass'))
    poses={r['pose']:vector(r)-oldside+newside+shaft for r in old('mass') if 'workshop'not in r['pose']}
    B=poses['park']
    save('replace_mass',[dict(item=n,**unpack(m))for n,m in [('G47 total',vector(old('mass')[0])),('remove bays',-oldside),('new D',V([r for r in R if r['id'][0]!='U'])),('new U',V([r for r in R if r['id'][0]=='U'])),('roller change',shaft),('G48',B)]])
    M=[dict(pose=k,**unpack(v),margin110=110-v[0])for k,v in poses.items()]
    parts=[];studies=[]
    for s in ['D','U']:
        q=[r for r in R if ('U' if r['id'].startswith('U')else 'D')==s]
        bay=V(q);c=V([r for r in q if r['group']=='car'])
        for name,t in [('bay',bay),('car',c)]:
            parts.append(dict(side=s,item=name,**unpack(t)))
        for tag,t in [('lifted',B-c),('extended',B+np.array([0,0,c[0]*240*(1 if s=='D'else -1),0]))]:
            M.append(dict(pose=s+tag,**unpack(t),margin110=110-t[0]))
        for n,bolts in product((1,2),(1,2)):
            F=bay[0]*4.5*g/n;d=abs(bay[2]/bay[0])-128
            Q=F*d
            studies.append(dict(side=s,ears=n,bolts=bolts,F=F,moment_Nm=Q*.001,
              M6_eq=hypot(5000+1.5*Q/20/bolts,3**.5*F/bolts),web=6*Q/(12*22**2),
              deflect=F*d**3/(3*69000*(12*22**3/12)),pilot=F/24,root_yaw=F*(47+abs(bay[1]/bay[0]))*.001 if n==1 else 0))
    save('mass',M);save('modules',parts);save('ears',studies)
    return poses,max(t['moment_Nm']for t in studies)
def coeff(x,y):
    return np.array([(.5+sx*(x+13)/378)*(.5+sy*y/472)for sx,sy in sxy])
def limit(x,y):
    return min(.5+abs(x+13)/378,.5+abs(y)/472)
def lip(p,M):
    rows=[];t=[]
    for pose,u in p.items():
        m=u[0];x,y,z=u[1:]/m
        for margin in [0,24]:
            X=x+margin;Y=y-margin
            for label,f in [('elastic',max(coeff(X,Y))),('rigid-bound',limit(X,Y))]:
                for h,d in product((3,6.35),(.055,.07)):
                    arm=(135*h-h*h)**.5/1000
                    torque=1.5*m*g*(f*arm+d*R)
                    rows.append(dict(pose=pose,shift=margin,model=label,corner=f,h=h,drag=d,Nm=torque,
                       margin=23.6-torque,max_corner=(23.6/(1.5*m*g)-d*R)/arm,need_mu=torque/1.5/(R*m*g*f)))
                if pose!='park':continue
                for share,posts in product([0,.5,.75,1.0],[1,2]):
                    F=m*g*f*1.5
                    tot=F*118+1000*M
                    H=tot*share/95
                    T=(tot-F*7)*(1-share)*1.5/posts/7
                    V=hypot(H,.6*F)/posts
                    e=hypot(5000+T,3**.5*V);r=hypot(8000+1.5*H/posts,3**.5*F/posts)
                    t.append(dict(shift=margin,model=label,live=posts,share=share,wheel=F,totalNm=tot/1000,H=H,M6=e,M8=r,
                     margin6=11600-e,margin8=21200-r,lipMPa=H/(2.5*6),tapMPa=(8000+1.5*H/posts)/(.5*math.pi*6.65*17)))
    save('lip',rows);save('couple',t)
def support(p):
    r=[]
    for pose,u in p.items():
        m=u[0];X,Y,Z=u[1:]/m
        for (sx,sy),gap,delta in product(sxy,[2,3],[0,24]):
            x=X+delta*sx;y=Y+delta*sy
            n=np.array([sx/189,sy/236]);n/=np.linalg.norm(n)
            d=np.dot([x+13,y],n)
            at=np.array([38.2,224.2*sy])
            a=n@at
            for crush in [0,5.8]:
                theta=math.atan((gap+crush)/a) if d>0 else 0
                drop=d*sin(theta)+Z*(1-cos(theta))
                energy=m*g*drop/1000
                # Polygon edges normalised; rotate CG to worst nominal projected approach, static support only.
                pts=[[189*b,236*c]for b,c in sxy if (sx,sy)!=(b,c)]+[at.tolist()]
                normals=ConvexHull(pts).equations
                xy=np.array([x+13,y])+n*(Z*sin(theta)+d*(cos(theta)-1))
                edge=-max(normals[:,:2]@xy+normals[:,2])
                r.append(dict(pose=pose,lost_x=sx,lost_y=sy,gap=gap,crush=crush,delta=delta,d=d,arm=a,
                 deg=degrees(theta),drop=drop,work_J=energy,factored_J=energy*1.25,room5_65=5.65-energy*1.25,
                 Favg_N=energy*1000/crush if crush else '',edge=edge))
    save('backup',r)
def brake(p):
    # LP in N, x direction longitudinal opposing motion. Zero net lateral force and yaw.
    rows=[]
    for name in ['park','pull_down0.0']:
        m=p[name][0];x,y,z=p[name][1:]/m
        press=0 if name=='park' else 22.2
        for bias,mu,alpha,stop in product([0,24],[.35,.60],[0,.33,1],[0,1]):
            X=x+bias;Y=y-bias
            decel=stop*.05
            # +X virtual force at actual CG. Driving drag at ground not credited.
            fx=m*g*decel+press+m*g*.02
            normals=m*g*coeff(X+z*(decel+.02)+1219*press/(m*g),Y)
            arms=np.array([[a*189-13-X,b*236-Y]for a,b in sxy])/1e3
            for lost in [[],[0],[1],[2],[3],[0,2],[1,3]]:
                c=-np.r_[np.ones(4),np.zeros(4)]
                A=[];B=[];bounds=[]
                for i,t in enumerate(normals):
                    bounds.append((0,0 if i in lost else 23.6/R))
                    for j in range(12):
                        ang=math.pi*(2*j+1)/12
                        axis=np.zeros(8);axis[i]=cos(ang);axis[4+i]=sin(ang)
                        A.append(axis);B.append(t*mu*cos(math.pi/12))
                bounds.extend([(-alpha*mu*t,alpha*mu*t)for t in normals])
                rhs=press*(-263-Y)/1000
                solution=linprog(c,A,B,[np.r_[np.zeros(4),np.ones(4)],np.r_[arms[:,1],arms[:,0]]],[0,rhs],bounds=bounds,method='highs')
                f=-solution.fun if solution.success else 0
                rows.append(dict(case=name,shift=bias,mu=mu,lateral=alpha,stop=stop,lost=''.join(map(str,lost))or 'none',
                  low_N=min(normals),demand=fx,torque=rhs,solved=int(solution.success),cap=f,margin=f-fx,possible=int(f>=fx and min(normals)>0)))
    save('authority',rows)
def keep(p):
    test=[]; hold=[]
    for trial in [500,1000,1670,2505,3340]:
        M=trial*99
        for n,a in [(1,0),(2,0),(0,1),(1,1),(2,1)]:
            # Centre M12 vs M6 load fraction sensitivities. n=1 adverse uses short 6 mm compressive edge.
            for share in ([0,.5,1]if n*a else [0 if n else 1]):
                Tlarge=1.5*M*share/20
                Tsmall=1.5*M*(1-share)/(40 if n==2 else 6)
                m6=hypot(4000+Tsmall,(3**.5)*.6*trial/max(n,1)) if n else 0
                m12=hypot(12000+Tlarge,(3**.5)*.6*trial) if a else 0
                land=math.pi*(18**2-13.2**2)/4
                # washer beam simply supported across bore, 40 mm strip, centre pull, 6 mm thickness
                test.append(dict(contact=trial,moment=0.001*M,M6left=n,M12left=a,share12=share,M6eq=m6,M12eq=m12,
                  M6margin=11600-m6 if n else '',M12margin=48900-m12 if a else '',
                  small_tap=(4000+Tsmall)/(.5*math.pi*5*9) if n else '',
                  bridge_MPa=1.5*(12000+Tlarge)*26.3/(40*6**2) if a else '',
                  large_seat=(12000+Tlarge)/land if a else '',bore_MPa=trial/26/9.8,
                  pin_bend=32*M/math.pi*26/(26**4-12**4)))
    for pose,b in p.items():
        m=b[0];x,y,z=b[1:]/m
        for (sx,sy),condition in product(sxy,['static','braking','brake+offset','pull']):
            ax=.05 if 'brak'in condition else 0
            xc=x+13+ax*z+24*sx*int(condition=='brake+offset')+22.2*1219/(m*g)*int(condition=='pull')
            yc=y+24*sy*int(condition=='brake+offset')
            margin=-(xc*sx/189+yc*sy/236)/hypot(1/189,1/236)
            hold.append(dict(pose=pose,x=sx,y=sy,condition=condition,actual_x=xc-13,actual_y=yc,three_support=margin,stable=int(margin>=0)))
    save('keeper_strength',test);save('unsupported',hold)
def stack():
    t=[];w=[]
    for p in data('modules'):
        if p['item']!='car':continue
        s=p['side'];m=float(p['kg']);d=156 if s=='U' else 96
        for yaw,err,roll,pitch,h in product((0,.25,.5,1),(.15,.5,1.25),(0,.1,.25),(0,.1),(.1,.35)):
            a=radians(yaw);dx=211.5*(cos(a)-1)+d/2*sin(a)+err
            rise=423*abs(sin(radians(roll)))+d*abs(sin(radians(pitch)))
            # Terminal and crown roof allow 3 mm at centres to stationary roof, floor edge extends ~212 beyond centre
            crown=(211.5+abs(31.5-(-129)))*sin(radians(roll))+d*sin(radians(pitch))
            rear=(211.5)*sin(a)+d/2*(cos(a)-1)
            t.append(dict(side=s,yaw=yaw,offset=err,roll=roll,pitch=pitch,step=h,lateral=3-dx,
              overlap=6-dx,uplift=5.75-rise-h,shelf=3-crown-h,approach=.50-h,seat=.50-h-rear,
              primary=int(dx<3 and 5.75>=rise+h and .50>=h),height_pass=int(crown+h<3),all_constraints=int(dx<3 and 5.75>=rise+h and .50>=h+rear and crown+h<3)))
        for mult in [1.5,4.5]:
            F=m*g*mult
            for count in [1,2]:
                V=F/count
                w.append(dict(side=s,factor=mult,live=count,N=V,axial4=V+1800,edge_MPa=V/(3*22),pry=1.5*V*12/6,eq_M4=1800+1.5*V*12/6,
                  proof_room=5100-1800-1.5*V*12/6,stub=V/(4*3),receiver_defl=V*178**3/(48*69000*24*20**3/12)))
    save('stack',t);save('latches',w)
if __name__=='__main__':
    p,m=ledger();lip(p,m);support(p);brake(p);keep(p);stack()
