"""Shop-only support and registration requirements. Never assign a capacity to a fixture from these tests."""
from envelope import *
from math import sin,radians,hypot,sqrt
floor=[];fall=[];grid=[];forces=[];tro=[];seat=[]
# Full support plane with no holes under work. No underside tool route assumed. No moving bed or transfer.
for label,i,p in [('front',1,a),('back',-1,b)]:
    bed={'solid face':box(*sorted((-72*i,-110*i)),-224,224,120,965)}
    test('continuous plane',label,p,bed,floor)
    low={k:v for k,v in p.items()if k.startswith(('post','rib_'))and ((bb(v)[0]+bb(v)[3])*i<0)and ('gusset'not in k and 'nut'not in k and 'M5'not in k)}
    assert len(low)==5
    for d in (0,.05,.10,.2,2):
        test('individual drop',label+' '+str(d),{k:v.translate((-d*i,0,0))for k,v in low.items()},bed,fall)
    # Broad calibrated backup face under the low ladder. Independent host closure outside of it remains necessary.
    for k,v in low.items():
        f1=sorted(v.Faces(),key=lambda s:s.Area(),reverse=True)
        area=sum(s.Area()for s in f1 if abs(bb(s)[0]+i*72)<1e-4 and abs(bb(s)[3]+i*72)<1e-4)
        seat.append(dict(face=label,id=k,true_lower_mm2=area))
    for k,v in p.items():
        if k.startswith('rib_')and (k.endswith('_415')or k.endswith('_855')or k.endswith('_218'))and k not in low:
            # Guaranteed free straight-line gap if lower member missing is intentionally not credited.
            x,y,z,X,Y,Z=bb(v)
            tro.append(dict(face=label,id=k,top_to_bed=min(abs(x+72*i),abs(X+72*i)),top_to_intact_low=min(abs(x+52*i),abs(X+52*i))))
save('bed',floor);save('loose',fall);save('land',seat);save('far-rib',tro)
# Existing workface plus workshop options. Check continuous registration under a 20-wide extrusion.
# Grid origins and edge offset are explicit hypotheses. A support-line interruption requires a bridge or new datum.
for brand,pitch,rhole,reach,yHole,zHole,kind in [('MFT',96,10,80,192,288,'centered'),
      ('MFT',96,10,76.2,192,288,'imperial reach'),
      ('ArcFlat',50.8,8.128,82.55,177.8,279.4,'half pitch'),
      ('ArcFlat',50.8,8.128,82.55,203.2,254,'centered')]:
    yvalues=[yHole+j*pitch for j in range(-10,10)]
    zvalues=[zHole+j*pitch for j in range(-12,12)]
    for move,angle in product((0,1.3,2,4,6),(0,.2,.5,1)):
        post=min(abs(y-125)for y in yvalues)-10-rhole-move-352.5*sin(radians(angle))
        # S42 table origin z=560.5. Inspect all three face-down ribs.
        ribs=[min(abs(z-(c-560.5))for z in zvalues)-10-rhole-move-135*sin(radians(angle)) for c in (218,415,855)]
        side=yHole-125
        capacity=reach-side-move-352.5*sin(radians(angle))
        depth=sqrt(max(0,reach**2-side**2))
        grid.append(dict(brand=brand,phase=kind,angle=angle,translation=move,post=post,lower=ribs[0],middle=ribs[1],upper=ribs[2],
            caul_coverage=min(post,*ribs),reach_reserve=capacity,contact_at_z=zHole-depth))
save('matrix',grid)
# Slippage and first-lift. An assumed 20 N lateral at h=229, resting on lines ±125. No friction safety credit.
# Each surviving hold-down on the lifting side is assumed to contribute P with a 250mm lever.
with (src/'balance.csv').open()as f:loads=list(csv.DictReader(f))
for t in loads:
    m=float(t['kg']);y=abs(float(t['cg_robot'].split()[1]))
    h=229 if t['scope']=='covers'else 144
    for n,F,mu,H in product((0,1,2),(0,10,25,50),(.1,.2,.4),(10,20,40)):
        # n surviving clamps on lifted side only. Other side is not credited.
        margin=m*9.80665*(125-y)+n*F*250-H*h
        forces.append(dict(face=t['up'],scope=t['scope'],count=n,F=F,mu=mu,H=H,mass=m,edge_Nm=margin/1000,
                       horizontal_residual_N=max(0,H-mu*(m*9.80665+n*F)),required_stop_no_friction_N=H,
                       loaded_lip_proxy_MPa=F/(2*1.5*36),passive_retention=0))
save('hold',forces)
# Full post group attachment demand. No material rating or bolt preload is credited.
mount=[]
for ux,uy,h,m,aacc,lost in product((0,.10),(0,.08),(.72,.85),(20,40,55),(.3,1,2.4),(-1,0,1,2,3)):
    pts=np.array([pt for k,pt in enumerate(product((-.062,.062),(-.125,.125)))if k!=lost])
    mat=np.stack((np.ones(len(pts)),*pts.T))
    assert np.linalg.matrix_rank(mat)==3
    peak=-1
    for ang in range(0,360,10):
        fx,fy=m*aacc*np.array([np.cos(radians(ang)),np.sin(radians(ang))])
        W=m*9.80665
        res=np.array([W,W*ux+fx*(h-.424),W*uy+fy*(h-.424)])
        R0=np.linalg.lstsq(mat,res,rcond=None)[0]
        assert np.max(abs(mat@R0-res))<1e-5
        if max(0,-min(R0))>peak:
            peak=max(0,-min(R0));governs=ang
    mount.append(dict(m=m,x=ux,y=uy,z=h,a=aacc,lost=lost,angle=governs,external_uplift_N=peak))
save('mount',mount)
print('support',len(floor),len(fall),len(grid),len(forces),len(mount))
