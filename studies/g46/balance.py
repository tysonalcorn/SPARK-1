# SPDX-License-Identifier: MIT
from core import *
import numpy as np
from scipy.spatial import ConvexHull
G=9.80665
def vec(m,x,y,z):
    return np.array([1,float(x),float(y),float(z)])*float(m)
def v(r,f='kg'):return vec(float(r[f])/(1000 if f=='g' else 1),*[r[k]for k in 'xyz'])
def masses():
    old=read(package('L23').read(next(k for k in package('L23').namelist() if k=='centres.csv')))
    b=(src/'centres.csv').read_bytes()
    assert sha256(b).hexdigest()=='2d64685902ac8296fbcb82b3a58c3d3d01771cc8d40466cbf43ea7a9df4bf959'
    (home/'input'/'L24centres.csv').write_bytes(b)
    new=read(b)
    delta={'L23 geometric':-sum(v(r,'g') for r in old),'L24 geometric':sum(v(r,'g') for r in new),
           'G45 support':-sum(v(r)for r in sub('support_mass')),'G46 support':sum(v(r) for r in data('metal'))}
    save('change',[dict(item=k,kg=t[0],x=t[1]/t[0],y=t[2]/t[0],z=t[3]/t[0])for k,t in delta.items()])
    print('signed kg',[(k,round(t[0],4))for k,t in delta.items()])
    out=[]
    for r in e('updated_mass'):
        if r['head']!='schedule':continue
        for shoulder in [80,90]:
            q=v(r)+sum(delta.values())+vec(.43 if shoulder==90 else 0,-12.6,-263,930)
            m,x,y,z=q
            out.append(dict(pose=r['pose'],prop=r['prop'],wheel=r['wheel'],bay=r['bay'],shoulder=shoulder,
                kg=m,x=x/m,y=y/m,z=z/m,residual=110-m,absMx=abs(y)*G/1000,absMy=abs(x)*G/1000))
    save('mass',out)
    return [q for q in out if q['wheel']=='5' and q['bay']=='20']
half=189;track=236;arm=224.2;shiftX=38.2
wheels={(i,j):[half*i,track*j] for i,j in product([1,-1],repeat=2)}
def margin(poly,pt):
    h=ConvexHull(poly).equations
    return -max(h[:,:2]@pt+h[:,2])
def reactions(poly,pt):
    return np.linalg.solve(np.array([[*p,1]for p in poly]).T,np.r_[pt,1])
def support(rows):
    res=[]; peaks=[]
    for r,(sx,sy) in product(rows,wheels):
        sign=np.array([sx/half,sy/track])
        nhat=sign/np.linalg.norm(sign)
        D=np.array([shiftX,sy*arm])@nhat
        opp=[v for p,v in wheels.items() if p!=(sx,sy)]
        diag=[v for (i,j),v in wheels.items() if i*sx+j*sy==0]
        M=r['kg'];mg=M*G
        for dx,dy,slope,ax,gap in product([-20,0,20],[-20,0,20],[0,.01],[0,.05,.10],[1,2,3]):
            # Grade and acceleration aligned to missing corner. Static loads and extra effective gravity moment are separate.
            z=r['z'];p=np.array([r['x']+13+dx,r['y']+dy])
            e=p+nhat*(slope+ax)*z
            d=e@nhat; base=margin(opp,e);a=atan2(gap,D) if d>0 else 0
            D2=hypot(D,gap)
            drop=d*sin(a)+z*(1-cos(a))
            shift=z*sin(a)+d*(cos(a)-1)
            u=e+shift*nhat
            catch=[*(diag),nhat*(D2-D)+[shiftX,sy*arm]]
            poly=catch if d>0 else opp
            normal=reactions(poly,u)*mg
            roll=normal[-1] if d>0 else 0
            reserve=margin([*opp,catch[2]],u)
            face=margin(poly,u)
            # Projected potential change. For sloped/accelerated cases use equivalent longitudinal bias, not a time integration.
            J=mg*drop/1000
            res.append(dict(pose=r['pose'],shoulder=r['shoulder'],lostX=sx,lostY=sy,dx=dx,dy=dy,grade=slope,ax_g=ax,gap=gap,
             original_mm=base,roll_deg=degrees(a),drop_mm=drop,J=J,contact_mm=reserve,facet_mm=face,
             min_N=min(normal),roller_N=roll,max_drive_N=max(normal[:-1] if d>0 else normal),
             factored1mm_N=1.5*(roll+1000*J),factored05mm_N=1.5*(roll+2000*J),factored3mm_N=1.5*(roll+1000*J/3)))
    save('loss',res)
    for key,q in [('nominal',[p for p in res if p['gap']==2 and p['dx']==p['dy']==p['ax_g']==p['grade']==0]),('static',[p for p in res if p['ax_g']==0]),('slow',[p for p in res if p['ax_g']<=.05]),('all',res)]:
        print(key,len(q),min(r['original_mm']for r in q),min(r['contact_mm']for r in q),max(r['roller_N']for r in q),max(r['factored05mm_N']for r in q),max(r['max_drive_N']for r in q))
        for stroke in [.25,.5,1,2,3]:
            F=max(1.5*(r['roller_N']+1000*r['J']/stroke)for r in q)
            peaks.append(dict(case=key,stroke=stroke,min_average_N=F,rolling_reference=350*G,
             overload_ratio=F/(350*G),stub26_MPa=32*F*104/math.pi/26**3,stub20_MPa=32*F*20/math.pi/20**3,
             bore_avg_MPa=F/26/9.8,flange_tension=F*104/15,M12_req_N=18000+F*104/15))
    save('roller',peaks)
if __name__=='__main__':support(masses())
