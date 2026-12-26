"""Alternative mounts on a shared parked upper. Dimensions in mm."""
from core import *
M={r['id']:r for r in csv.DictReader(open('L21-mass.csv'))}
S=unpack('L21-integration')
A={k:v for k,v in S.items()if k in M and M[k]['group']in ('spinning crown','upper','guard','collar foot')}
B={k:v for k,v in S.items()if k not in M}
P={k:v for k,v in B.items()if '-U24_neck' in k}
assert len(P)==6 and len(A)==668 and len(B)==1247
W=unpack('L21-desk')
floor={'grid':W['grid_54638'].translate((0,0,-103))}|{k:q.translate((0,0,-103))for k,q in W.items()if k.startswith('site_M6')}
mass=[];checks=[]
def add(dest,k,q,g,mat='Al',wt=None):
    q=q.clean()
    assert len(q.Solids())==1 and q.isValid()and k not in dest,k
    dest[k]=q
    mass.append(dict(id=k,scope=g,material=mat,grams=round(wt if wt else vol(q)*(.0027 if mat=='Al'else .00785),6),bounds=brief(q),release=0))
def bolt(dest,k,x,y,z,n,t,g):
    r,h,af,R={3:(1.5,3,2.5,2.84),4:(2,4,3,3.55),5:(2.5,5,4,4.38),6:(3,6,5,5.11)}[t]
    add(dest,k,cap(x,y,z,r,h,n,af,R),g,'steel')
def check(st,k,q,obs):
    for j,v in obs.items():
        if k==j or not overlap(bb(q),bb(v)):continue
        h=vol(q.intersect(v))
        if h>1e-5:print('HIT',st,k,j,round(h,3),flush=True)
        checks.append(dict(scope=st,part=k,other=j,mm3=round(h,7),release=0))
def base(vehicle):
    # One plate with four diagonal arms. Full material left at posts.
    a=ring(43,68,865,873)
    for i,j in product((-1,1),repeat=2):
        ang=math.degrees(math.atan2(116*j,62*i))
        arm=box(41,132,-12,12,865,873).rotate((0,0,0),(0,0,1),ang)
        pad=box(*sym(i,43,84),*sym(j,99,136),865,873)
        a=a.fuse(arm).fuse(pad)
        x,y=76*i,111*j
        a=a.fuse(cz(x,y,873,877.7,6.5))
        a=bore(bore(a,x,y,864,879,2.85),x,y,864,870.5,4.9)
        if vehicle:
            for u in ([62]if j>0 else[52,72]):
                a=bore(bore(a,i*u,125*j,864,874,2.8),i*u,125*j,871.5,874,5.1)
        else:a=bore(a,62.5*i,112.5*j,864,874,3.55)
    return drill(a,59,864,875,2,6,30).clean()
for k,q in A.items():mass.append(dict(id=k,scope='common',material='L21',grams=float(M[k]['g']),bounds=brief(q),release=0))
for k,q in P.items():mass.append(dict(id=k,scope='body posts',material='steel',grams=round(vol(q)*.00785,6),bounds=brief(q),release=0))
V={};D={}
# N9 grommet leaves a radial gap in the new crown. Two captured halves are a soft-material trial.
del A['N9_grommet']
mass=[r for r in mass if r['id']!='N9_grommet']
seal=ring(11.8,14.85,980.6,984.8).fuse(ring(11.8,16.5,979.6,980.6)).fuse(ring(11.8,16.5,984.8,985.8))
for i in [-1,1]:
    q=seal.intersect(box(*sym(i,.08,17),-17,17,979,987))
    check('seal','split'+str(i),q,A)
    add(A,'split'+str(i),q,'common','soft',vol(q)*.0012)
bracket=box(-11,11,-63,-45,862,865).fuse(box(-11,11,-63,-60,786,862)).fuse(box(-11,11,-60,-17.5,786,789))
bracket=bracket.fuse(cz(0,-20,789,797,1.2))
yoke=base(True)
for t in [-1,1]:
    bracket=bore(bracket,t*7,-52,861,866,1.75)
    yoke=bore(yoke,t*7,-52,864,874,1.5)
    add(V,'fork_M3_'+str(t),cap(t*7,52,0,1.5,3,10,2.5,2.84).rotate((0,0,0),(1,0,0),180).translate((0,0,862)),'vehicle','steel')
add(V,'fork',bracket,'vehicle')
add(V,'Y_plate',yoke,'vehicle')
T=base(False).fuse(box(53,78,-24,24,865,873)).clean()
for t in [-1,1]:
    T=bore(T,68,19*t,864,874,1.5)
    bolt(D,'saddle_M3_'+str(t),68,19*t,891.5,25,3,'bench')
add(D,'T_plate',T,'bench')
for lo,hi,k in [(873,883.5,'rest'),(883.5,891.5,'keeper')]:
    c=box(62,74,-24,24,lo,hi)
    for t in [-1,1]:
        c=bore(c,68,t*19,lo-1,hi+1,1.8)
        c=c.cut(cx(61,75,t*5.5,883.5,4.6))
    add(D,'cable_'+k,c,'bench','polymer',vol(c)*.00127)
# Separate static bench. Six pillars share the retained 60 PCD and clear the open tail route.
for x,y in product([-62.5,62.5],[-112.5,112.5]):bolt(D,'bench_M6'+str((x,y)),x,y,873,18,6,'bench')
top=ring(17,67,970.7,980.7)
top=drill(top,30,969,982,2,6,30)
for i,(x,y) in enumerate(station(59,6,30)):
    pillar=cz(x,y,873,970.7,7)
    pillar=bore(pillar,x,y,953,972,2)
    add(D,'spacer_'+str(i),pillar,'bench')
    pillar=bore(pillar,x,y,872,890,2)
    D['spacer_'+str(i)]=pillar
    mass[-1]['grams']=round(vol(pillar)*.0027,5)
    # Existing grid blocks under-entry. Counterbore recesses credited only off board.
    D['T_plate']=bore(bore(D['T_plate'],x,y,864,875,2.35),x,y,864,869.5,4.2)
    add(D,'foot_M4_'+str(i),cap(x,-y,0,2,4,16,3,3.55).rotate((0,0,0),(1,0,0),180).translate((0,0,869.5)),'bench','steel')
    top=bore(bore(top,x,y,970,982,2.35),x,y,976,982,4.2)
    bolt(D,'upper_M4_'+str(i),x,y,976,16,4,'bench')
next(r for r in mass if r['id']=='T_plate')['grams']=round(vol(D['T_plate'])*.0027,5)
add(D,'T_cap',top,'bench')
# High race, matched housing, direct mount. Rotation around Z.
case=ring(47.08,50.5,873,951).fuse(ring(50.5,66,873,879)).fuse(ring(45.5,55,951,964.2)).fuse(ring(48,55,964.2,972.2))
for i,(x,y)in enumerate(station(59,6,30)):
    case=bore(case,x,y,872,880,2.35)
    bolt(V,'case_M4_'+str(i),x,y,879,12,4,'vehicle')
cover=ring(45.5,55,972.2,978.7)
for i,(x,y)in enumerate(station(51.5)):
    case=bore(case,x,y,956,974,1.5)
    cover=bore(bore(cover,x,y,971,980,1.8),x,y,975.2,980,3.12)
    bolt(V,'outer_M3_'+str(i),x,y,975.2,12,3,'vehicle')
# Motor cable service port, either use after radial withdrawal or prefeed with the case off.
case=case.cut(box(39,60,-16,16,882,908))
add(V,'housing',case,'vehicle')
add(V,'outer_clamp',cover,'vehicle')
add(V,'CRBS808VUU',ring(40,48,964.2,972.2),'vehicle','reserve',122)
add(V,'TBM2G09413A',ring(23.49,47.02,912,936.19),'vehicle','reserve',510)
spool=ring(17,23.44,902,959.2).fuse(ring(17,42,959.2,964.2)).fuse(ring(17,40,964.2,972.2))
capin=drill(ring(17,42,972.2,980.7),30,971,982,2,6,30)
for i,(x,y)in enumerate(station(23)):
    spool=bore(spool,x,y,959.5,973,2)
    capin=bore(bore(capin,x,y,971,982,2.35),x,y,976,982,3.94)
    bolt(V,'inner_M4_'+str(i),x,y,976,14,4,'vehicle rotating')
driver=box(-23,23,-4,4,897,902).intersect(cz(0,0,896,903,23)).fuse(cz(0,0,788,902,6.3))
for i,s in enumerate([-1,1]):
    driver=bore(driver,s*20.2,0,896,903,1.75)
    x,y=s*20.2/2**.5,s*20.2/2**.5
    spool=bore(spool,x,y,901,915,1.5)
    add(V,'driver_M3_'+str(i),cap(x,-y,0,1.5,3,12,2.5,2.84).rotate((0,0,0),(1,0,0),180).translate((0,0,897)),'vehicle rotating','steel')
add(V,'rotor',spool,'vehicle rotating')
add(V,'rotary_driver',driver.rotate((0,0,0),(0,0,1),45),'vehicle rotating')
add(V,'inner_clamp',capin,'vehicle rotating')
for k,q in floor.items():mass.append(dict(id=k,scope='workholding',material='grid'if k=='grid'else'steel',grams=3100 if k=='grid'else round(vol(q)*.00785,6),bounds=brief(q),release=0))
save('mass',mass)
from collections import Counter
c=Counter()
for r in mass:c[r['scope']]+=r['grams']
print('MASS',c,'solids',len(V),len(D),len(A),len(B),flush=True)
for g,new,old in [('vehicle',V,A|B),('bench',D,A|floor)]:
    obs=dict(old)
    for k,q in new.items():
        check(g,k,q,obs)
        obs[k]=q
    save_cad(g+'-parts',{k:q for k,q in new.items()if k not in ('CRBS808VUU','TBM2G09413A')})
    export(g,obs)
save_cad('seal',{k:q for k,q in A.items()if k.startswith('split')})
save('fit',checks)
print(len(checks),sum(q['mm3']>0 for q in checks))
