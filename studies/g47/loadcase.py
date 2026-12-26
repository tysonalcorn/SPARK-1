# SPDX-License-Identifier: MIT
"""Reconcile moments, statics, lip torque, stop controllability and captured backup. No operational control."""
from foundation import *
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
    station=next(r for r in inp('contactors')if r['case']=='A'and r['GX11_beyond_D_allowance']=='2')
    rows=[];tot=np.zeros(4)
    def add(k,v):
        nonlocal tot
        tot=tot+v
        rows.append(dict(item=k,**unpack(v),total=tot[0],CGx=tot[1]/tot[0],CGy=tot[2]/tot[0],CGz=tot[3]/tot[0]))
    add('EE47A 4 GX11 conservative',vector(station))
    add('retain conditional hub',.128153497*np.array([1,0,0,903.0328]))
    add('HJ2-90 conversion',sum(map(vector,old('mass90'))))
    aa=[r for r in inp('dims')if r['case']=='A']
    add('retire EE47 flat housing',-sum(boxvec(r)for r in aa if r['group'].endswith('cover')))
    for key in ['beam_mass','pull_delta','shell_delta']:
        add(key,sum(map(vector,data(key))))
    add('nose',sum(map(vector,data('guard_delta'))))
    for sign in (-1,1):
        add('guides and boot relocation '+str(sign),sum(vector(r)for r in data('guide_delta')+data('port_delta')if sign*float(r['kg'])>0))
    save('ledger',rows)
    poses={r['pose']:vector(r) for r in old('final_mass')if r['scope']=='embedded' and r['shoulder']=='90'}
    out={k:tot+t-poses['park']for k,t in poses.items()}
    tab=[dict(pose=k,**unpack(t),margin110=110-t[0])for k,t in out.items()]
    for p,sign in [('D',1),('U',-1)]:
        block=sum(vector(r) for r in data('cart_mass') if r['id'].startswith(p))
        for weight,dist in [(1,120),(1,240),(0,240)]:
            v=tot-(1-weight)*block+np.array([0,0,sign*dist*weight*block[0],0])
            tab.append(dict(pose='workshop-'+p+str(weight)+'-'+str(dist),**unpack(v),margin110=110-v[0]))
    save('mass',tab)
    bodies=[];paths=[]
    for sign,side in [(1,'D'),(-1,'U')]:
        t=sum(boxvec(r) for r in aa if r['group']!='drive'and not r['group'].endswith('cover') and sign*boxvec(r)[2]>0)
        for k in ['beam_mass','pull_delta','shell_delta','guide_delta','port_delta']:
            t+=sum(vector(r)for r in data(k)if sign*float(r['y'])>0 and r['id']not in ('L_rail','R_rail')and not r['id'].startswith('T8_'))
        bodies.append(dict(side=side,**unpack(t)))
        length=abs(t[2]/t[0])-128
        for n,pins in product((1,2),(1,2)):
            F=t[0]*g*4.5/n;M=F*length
            paths.append(dict(side=side,live=n,screws=pins,force_N=F,arm=length,rootNm=M/1e3,
              root6_N=hypot(5000+1.5*M/20/pins,3**.5*F/pins),webMPa=6*M/12/22**2,
              webmm=F*length**3/(3*69000*(12*22**3/12)),pilotMPa=F/(8*3),toeMPa=1.5*M/(20*42*3),
              minimum_mu=F/(5000*pins),yawNm=F*(47+abs(t[1]/t[0]))/1e3 if n==1 else 0))
    save('pod_kg',bodies);save('root',paths)
    return out,max(t['rootNm']for t in paths)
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
def opening():
    boxes={r['id']:list(map(float,r['bounds'].split()))for r in data('vehicle')}
    rows=[]
    for yaw in [-10,-5,-2,0,2,5,10]:
        s=sin(radians(yaw));c=cos(radians(yaw))
        v=[(s*a[i]+c*a[j],k)for k,a in boxes.items() for i,j in product([0,3],[1,4])]
        b,B=min(v),max(v)
        rows.append(dict(yaw=yaw,start=b[0],left=b[1],end=B[0],right=B[1],width=B[0]-b[0],side=(812.8-B[0]+b[0])/2,
          plus25=(812.8-B[0]+b[0])/2-25,wide900=(900-B[0]+b[0])/2-25))
    save('width',rows)
if __name__=='__main__':
    p,m=ledger();lip(p,m);support(p);brake(p);opening()
