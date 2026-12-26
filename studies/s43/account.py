"""Envelope and group accounting only. No credit for unknown strengths, drive time or untested restraints."""
from vehicle import *
import math
root=Path(sys.argv[1]);r46=root/'SPARK-1-R46-independent.zip'
assert h(r46)=='fa4cbd663834a522b4761c866fe3b7762fd54f7f62952ed0e0c8ff8ef05c2f39'
assert h(root/'SPARK-1-L20-review.zip')==next(x['sha256']for x in read(D/'inputs.csv')if 'L20' in x['name'])
parts=read(D/'paired-index.csv')
l20={r['id']:float(r['g'])for r in table(zipfile.ZipFile(root/'SPARK-1-L20-review.zip'),'all-mass.csv')}
M=Counter();out=[]
for r in parts:
    n=r['id']
    if n.startswith('L20-'):g=l20[n[4:]];group='L20 retained'
    elif n.startswith('S43-') or '-U24_neck'in n:
        typ='al' if n.startswith(('S43-spine','S43-bridge'))else 'steel'
        group='post fasteners' if '-U24_'in n else ('rail'if 'spine'in n else 'bridge' if typ=='al' else 'wing hardware')
        g=float(r['mm3'])*(.0027 if typ=='al'else .00785)
    else:continue
    M[group]+=g
    out.append(dict(id=n,category=group,grams=round(g,6),release=0))
save('upper',out);mass=sum(M.values())/1000;print('upper',len(out),mass,M)
assert len(parts)==1977 and len(out)==736
weights=table(zipfile.ZipFile(r46),'mass.csv');a=[]
for w in weights:
    for gross in [110,125]:
        gross1=float(w['partial_kg'])-float(w['L20_kg'])+mass+2.35
        a.append(dict(pack=w['pack'],gross_scenario=gross,oem_kg=70,adapter=float(w['plate_screws_kg']),shortposts=float(w['posts_kg']),s42_allowance=w['provisional_S42_kg'],upper_and_bolts=round(mass,6),bare_actuators=2.35,payload_pack=w['pack_kg'],partial_kg=round(gross1,6),unallocated=round(gross-gross1,6),with_arm_5_938_instead=round(gross-gross1+2.35-5.938,6),release=0))
save('reserve',a)
# No ride duration guarantee. Independent on-board traction clock treated separately.
b=[]
for w in a[:]:
    if w['gross_scenario']!=110:continue
    name=w['pack'];e=48*int(name[1:])
    for eta,res in [(.75,.2),(.65,.2)]:
        for mode,req in [('high',1391.28),('overlap and extra load',1710.18)]:
            planned=e*eta*(1-res)
            b.append(dict(pack=name,nominal_Wh=e,capacity_fraction=eta,dispatch_hold_fraction=res,available_Wh=round(planned,2),scope=mode,required_Wh=req,energy_delta=round(planned-req,2),trip_h=round(469.38/60,4),traction_clock_h_if_same_factors=round(469.38/60/eta/(1-res),4),no_export_clock=round((469.38-55.10)/60/eta/(1-res),4),OEM_average_W_max=round(1200*eta*(1-res)/(469.38/60),3),release=0))
save('energy',b)
# The trial receiver group uses a rigid-plane model only to define test demands.
stages={'post':[(-62,125),(62,125),(-52,-125),(-72,-125),(52,-125),(72,-125)],'wing':list(product([-77,-56,56,77],[-54,54])),'stay':list(product([-76,76],[-111,111]))}
loads=[]
for group,pts in stages.items():
    for loss in range(-1,len(pts)):
        p=np.array([v for j,v in enumerate(pts)if j!=loss],float)
        a=np.c_[np.ones(len(p)),p].T;u=p-p.mean(0)
        for az,ah in [(1,0),(4.5,3)]:
            for x,y,theta in product([-50,50],[-50,50],range(0,360,45)):
                dx,dy=np.array([math.cos(math.radians(theta)),math.sin(math.radians(theta))])*ah*mass*9.80665
                f=mass*9.80665*az
                moments=np.array([f,x*f+355*dx,y*f+355*dy])
                q=a.T@np.linalg.solve(a@a.T,moments)
                assert max(abs(a@q-moments))<1e-5
                moment=(x-p[:,0].mean())*dy-(y-p[:,1].mean())*dx
                t=u[:,::-1]*[-1,1]*(moment/(u**2).sum())+[dx/len(p),dy/len(p)]
                peak=max(np.linalg.norm(t,axis=1))
                loads.append(dict(group=group,lost='none'if loss<0 else str(pts[loss]),az=az,ah=ah,offset_X=x,offset_Y=y,heading=theta,uplift_N=round(max(0,-min(q)),3),reaction_N=round(max(q),3),shear_N=round(peak,3),release=0))
    z=[v for v in loads if v['group']==group]
    print(group, [max(v[k] for v in z) for k in ('uplift_N','reaction_N','shear_N')])
save('loads',loads)
# Each line is a challenge. No supplier tolerance is implied.
c=[]
for dl,dg,df,dn,angle,bias in product([-.20,0,.20],[-.10,0,.10],[-.1,0,.1],[-.1,0,.1],[0,.25,.5,1],[0,.05,.1]):
    l=10+dl;g=4.5+dg;lip=2+df;h=3.3+dn
    end=l-g-lip-h;nutlen=h+.8
    tilt=math.radians(angle)
    clearance=.1-bias-2.5*(1/math.cos(tilt)-1)-g*math.tan(tilt)
    c.append(dict(L=l,leg=g,lip=lip,depth=round(h,2),tilt=angle,bias=bias,tip_past_nut=round(end,4),gross_overlap=round(nutlen+min(end,0),4),slot_margin=round(6-l+g,4),bore_margin=round(clearance,4),release=0))
save('tolerance',c)
# Mix only geometry-based volumes with explicit material assumptions.
for group in ['corner43','panel43']:
    rows=read(D/(group+'.csv'))
    print(group,[(r['id'],round(float(r['mm3'])*.0027,2))for r in rows if r['id'] in ('bed','sample230','railA')])
log=[]
for tag in ('L20','adapter','bridge','neck-order','sequence','spine-check','floor'):
    t=read(D/(tag+'.csv'))
    for stage in sorted(set(r['stage'] for r in t)):
        a=[r for r in t if stage==r['stage']]
        log.append(dict(case=tag,stage=stage,rows=len(a),hits=sum(int(r['hits'])for r in a),rows_hit=sum(int(r['hits'])>0 for r in a),release=0))
save('audit',log)
print('loads',len(loads),'tolerances',len(c))

