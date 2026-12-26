"""Axial direct drive and two separate comparison seats. No operating approval."""
from shared import *
def unpack(name):
    with zipfile.ZipFile(name+'.zip')as z:return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
Y=unpack('receiver')
M={};bench={};R={};m=[];fit=[]
def add(k,q,group,material='al',g=None):
    q=q.clean()
    assert len(q.Solids())==1 and q.isValid(),k
    bag=bench if group.startswith('bench')else R if group.startswith('spinning')else M
    bag[k]=q
    m.append(dict(id=k,group=group,material=material,mass_g=round(g or vol(q)*(.0027 if material=='al'else .00785),5),bounds=brief(q),release=0))
def screw(k,x,y,z,L,group,m5=True):
    add(k,cap(x,y,z,*((2.5,5,L,4,4.38) if m5 else (2,4,L,3,3.55))),group,'steel')
def test(name,k,q,pool):
    hit=[]
    for j,v in pool.items():
        if k==j or not overlap(bb(q),bb(v)):continue
        val=vol(q.intersect(v))
        if val>1.e-5:hit.append((j,val))
    fit.append(dict(stage=name,id=k,targets=len(pool)-int(k in pool),count=len(hit),other=' '.join(j for j,v in hit),mm3=round(sum(v for j,v in hit),6),release=0))
    if hit:print(name,k,hit[:3],flush=True)
for k,q in L.items():
    if k.startswith(('yoke_M5','strap_','seat_','stay_')):
        if k.startswith(('stay_-','stay_1')):q=q.intersect(box(-85,85,-120,120,877,969.7))
        add(k,q,'collar foot','steel' if 'M5' in k else 'al')
for k,q in G.items():
    if k.startswith('N9_fixed'):
        q=q.cut(cz(0,0,889,910,103)).cut(cz(0,0,909,980,97)).clean()
        print('trim',k,len(q.Solids()),vol(G[k]),vol(q),flush=True)
        if len(q.Solids())>1:
            print('cutoffs',k,[(vol(v),brief(v))for v in q.Solids()])
            q=max(q.Solids(),key=vol)
        assert q.isValid() and len(q.Solids())==1
        G[k]=q
    if bb(q)[5]>974:
        q=q.intersect(box(-170,170,-170,170,890,974)).clean()
        assert q.isValid()and len(q.Solids())==1,k
        G[k]=q
# Stationary base plate, lower edge seats on independent rails.
b=ring(21,98,892.4,905.1).fuse(ring(47,61,905.1,906.1))
for a,t in product((-1,1),repeat=2):
    for j in (-1,1):b=bore(b,86.7*a,t*54+j*9.5,891,907,6.65)
for t in (-1,1):
    y=t*54
    # Full width 3 inch. 5/8 stock with two shallow locating lips around upper support.
    shoe=box(-43,43,y-38.1,y+38.1,852.625,868.5).cut(box(-45,45,y-19.85,y+19.85,867,870))
    for a,j in product((-1,1),repeat=2):
        x,v=a*30,y+j*30
        b=bore(b,x,v,891,907,2.9);b=bore(b,x,v,899.7,907,5.2)
        shoe=bore(shoe,x,v,851,870,2.5)
        screw('lower_M5_'+str((x,v)),x,v,899.7,45,'drive foot')
    add('lower_bar_'+str(t),shoe.cut(cz(0,0,850,870,31)),'drive foot')
# 8 recessed M5 outer bolts attach bearing to base. Housing outside loading faces.
bear=drill(drill(drill(ring(27.5,60,906.1,921.1),32.5,905,922,2.5),52.5,905,922,2.75),52.5,915.7,922,4.75)
add('CRBF5515ATUU',bear,'race','reserve',960)
for i,(x,y) in enumerate(station(52.5)):
    b=bore(b,x,y,891,908,2.5)
    screw('outer_M5_'+str(i),x,y,915.7,20,'race')
shell=ring(80,83,905.1,963).fuse(ring(83,95.5,905.1,915.1)).fuse(ring(77,80,933,937))
for i,(x,y)in enumerate(station(89,n=8,phase=8)):
    b=bore(b,x,y,891,907,2.5)
    shell=bore(shell,x,y,904,965,2.85)
    # Short flange bolt, 10 mm nominal entry.
    screw('case_M5_'+str(i),x,y,915.1,20,'frame')
add('stator_seat',shell,'frame')
for sign in [-1,1]:
    b=bore(b,67*sign,54*sign,891,900.4,3.25)
add('base',b,'drive foot')
# Actual bearing pitch circle and carrier material. Motor is one keep-out.
add('QTR_A_160_25N',ring(55.5,80,937,962.5),'motor','reserve',1144)
hub=ring(21,38,921.1,924.1).fuse(ring(21,55.5,924.1,931.1)).fuse(ring(41,55.5,931.1,970))
hub=drill(hub,32.5,920,933,2.8)
for i,(x,y)in enumerate(station(32.5)):
    screw('inner_M5_'+str(i),x,y,931.1,20,'spinning hub')
lid=ring(21,55.5,970,980.7)
for i,(x,y)in enumerate(station(48)):
    hub=bore(hub,x,y,952,971,2)
    lid=bore(lid,x,y,969,982,2.35)
    lid=bore(lid,x,y,975.8,982,3.95)
    screw('cap_M4_'+str(i),x,y,975.8,20,'spinning lid',False)
add('rotor_hub',hub,'spinning hub')
P=U['L_crown_plate']
crown=P.fuse(ring(13,36,980.7,984.7))
for i,(x,y)in enumerate(station(30,6,30)):
    lid=bore(lid,x,y,969,982,2)
    crown=crown.cut(cutseat(x,y,984.7))
    add('mount_M4_'+str(i),flat(x,y,984.48,12),'spinning crown','steel')
add('output_cap',lid,'spinning lid')
add('crown',crown,'spinning crown')
A={k:q for k,q in U.items()if k!='L_crown_plate'}
# Separate detached tabletop. Eight positive bolted seats on an external tapped foundation.
work=box(-152.4,152.4,-152.4,152.4,794.6,820)
for sign in (-1,1):
    for role,y,z,Z,w in [('drive',54*sign,867,892.4,38.1),('guard',125*sign,845,865,20)]:
        q=box(-127,127,y-w/2,y+w/2,z,Z)
        if role=='drive':
            q=bore(q,67*sign,y,z-1,894,3)
            add('locator_'+str(sign),cz(67*sign,y,878.4,898.4,3),'bench locator','steel')
        for d in (-1,1):
            x=d*108
            n=role+str((x,y))
            work=bore(work,x,y,794,821,4)
            foot=box(x-15,x+15,y-15,y+15,820,z)
            add('riser_'+n,bore(foot,x,y,819,z+1,4.5),'bench foot')
            q=bore(q,x,y,z-1,Z+1,4.5)
            s=883.5 if role=='drive' else 865
            if role=='drive':q=bore(q,x,y,s,Z+1,7)
            add('bench_M8_'+n,cap(x,y,s,4,8,80 if role=='drive'else 60,6,6.5),'bench bolt','steel')
        add('rail_'+role+str(sign),q,'bench rail')
add('site_boundary',work,'bench boundary')
save('mass',m)
# Supplier profile plus a separate wire-space gauge. Neither is installed or load bearing.
route=[]
for k,q in [('EH1256_body',cz(0,0,829,884,28)),('trunk',cz(0,0,884,980.7,16)),('low_exit',cz(0,0,805,829,15)),('grommet_d16',cz(0,0,980.7,984.7,8)),('grommet_d22',cz(0,0,980.7,984.7,11))]:
    for tag,env in [('table',bench),('tall rejected',Y)]:
        test(tag,k,q,env|M|R|G|A)
        route.append(fit.pop())
save('rotary',route)
save_cad('wire-reserve',{'EH1256_body':cz(0,0,829,884,28),'trunk':cz(0,0,884,980.7,16)})
for label,env in [('bench',bench),('frozen',Y)]:
    for k,q in (M|R|G|A).items():test(label,k,q,env)
for k,q in bench.items():test('table pair',k,q,bench)
for k,q in (M|R).items():test('internal',k,q,M|R|G|A)
save('seated',fit)
print(len(fit),sum(v['count']for v in fit),'counts',len(M),len(R),len(G),len(A),len(bench))
if not sum(v['count']for v in fit):
    export('table',bench|M|R|G|A)
    export('tall-rejected',Y|M|R|G|A)
    export('stage',M|R|bench)
    save_cad('parts',{k:q for k,q in (M|R|bench).items()if k not in ('site_boundary','CRBF5515ATUU','QTR_A_160_25N')}|{k:q for k,q in G.items()if k.startswith('N9_fixed')})
