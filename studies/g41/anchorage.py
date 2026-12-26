"""Sensitivity to loss of supporting faces. No substrate, preload or impact rating."""
from loads import *
# Place entire horizontal peak on one portal rail (other posts get no credit).
# x,y measured in right handed table coordinates. Extra vertical line model includes lost tower and max head as a sensitivity.
pts=np.array(list(product((225,263),(-127,0,127))),float)
sets={'intact':[], **{f'bolt {i}':[i]for i in range(6)},**{f'pair {i}':[i,i+3]for i in range(3)}}
B=[]
for name,lost in sets.items():
    p=np.delete(pts,lost,axis=0)
    q=p-p.mean(axis=0)
    M=np.stack((np.ones(len(p)),*p.T))
    for angle,at_y,H in product(range(0,360,5),(-54,54),(100.,337.1507362)):
        theta=math.radians(angle)
        Fx,Fy=H*math.cos(theta),H*math.sin(theta)
        dx,dy=np.array([230,at_y])-p.mean(axis=0)
        yaw=dx*Fy-dy*Fx
        shear=np.array([Fx,Fy])/len(p)+np.stack([-q[:,1],q[:,0]],axis=1)*yaw/(q*q).sum()
        assert abs(np.sum(q[:,0]*shear[:,1]-q[:,1]*shear[:,0])-yaw)<1.e-5
        for sense in (0,1):
            W=sense*9.80665*(8.528505+5.5)
            R=np.array([W,Fx*(865-162.6)+W*230,Fy*(865-162.6)+W*at_y])
            tension=np.linalg.lstsq(M,R,rcond=None)[0]
            assert np.max(abs(M@tension-R))<.0001
            T=np.maximum(0,-tension)
            S=np.linalg.norm(shear,axis=1)
            # Deliberately assume 75% proof preload, 2X prying, full load increment. No friction.
            worst=(np.hypot(33700*.75+2*T,math.sqrt(3)*S)).max()
            B.append(dict(loss=name,H=H,angle=angle,at_y=at_y,vertical_N=W,yaw_Nm=yaw*.001,
               U_N=T.max(),V_N=S.max(),demand_N=worst,proof_margin=33700-worst))
save('anchor', [max([r for r in B if r['loss']==k and r['H']==h and bool(r['vertical_N'])==s],key=lambda r:r['demand_N'])
 for k,h,s in product(sets,(100.,337.1507362),(False,True))])
# Rail check at one leg, anchored at y=0 after loss of end face. No independent torsional capacity claimed.
L=[]
for H,b,level in product((100,337.1507362),(76.2-2*11,38.1-2*6.6),(0,1,2)):
    # level 0: supported inert structure. 1: static head+torso. 2: 2mm drop into 0.1mm stroke, full head+torso.
    m=8.528505+5.5
    W=[0,m*g,2*m*g*(1+2/.1)][level]
    M=H*(865-175.3)+W*54
    I=b*12.7**3/12
    v=(H*(865-175.3)*54**2/2+W*54**3/3)/(200000*I)
    L.append(dict(H=H,width=b,level=level,W=W,root_Nm=M/1000,proxy_MPa=M*6.35/I,deflection_mm=v))
save('plate-loss',L)
# Shock, engagement, lower post pull-through and contact-line sensitivity. Extreme one screw carries loss of a full tension row.
J=[]
for H,pre,pry,n in product((100,337.1507362),(.5,.75),(1,1.5,2),(1,2)):
    T=H*680/20/n*pry
    req=math.hypot(19497*pre+T,math.sqrt(3)*H/n)
    J.append(dict(H=H,pre=pre,pry=pry,screws=n,increment=T,demand=req,surplus=19497-req,thread_proxy=(19497*pre+T)/area,
            head_land=(19497*pre+T)/(math.pi*(10**2-6.6**2)/4)))
save('prying',J)
# Bottoming, first-tab shank, play and 0.070 registration. No torque or fit recommendation.
L=[]
for bolt,tap,stack,end in [(25,10.2,12,0),(30,21.7,12.7,1),(40,19.4,25.4,1),(65,20,49.4,1),(90,20.6,74.8,1)]:
    for err,loss in product((0,1,2),(1,2)):
        into=bolt-stack
        L.append(dict(length=bolt,tapped=tap,plain=stack,blind=end,penetration=into,aggregate_error=err,incomplete=loss,engaged=min(tap,into-err)-loss,
                    bottom=tap-into-err-loss if end else '',project=into+err-tap if not end else ''))
save('threads',L)
# Worst opposing slip from portal foundation and table registration before side bearing. Angle in degrees.
M=[]
for deg,normal,bolt,base in product((0,.05,.10,.15),(.1,.25,.5),(.05,.15),(.05,.25)):
    gap=2-(865-175.3)*math.tan(math.radians(deg))-normal-bolt-base
    M.append(dict(tilt=deg,foot_shift=normal,post_shift=bolt,central_shift=base,reserve=gap,clear=int(gap>0)))
save('datum',M)
