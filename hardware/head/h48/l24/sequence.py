"""Rigid directional driver and screw-insertion screens by stage, not hand clearances."""
from core import *
rows=[]
a={r['id']:r['scope']for r in csv.DictReader(open('mass.csv'))}
m={r['id']:r['group']for r in csv.DictReader(open('L21-mass.csv'))}
for build in ['bench','joint']:
    D=unpack(build)
    strip=lambda k: m.get(k)=='upper' or k.startswith('split')
    frame={k:q for k,q in D.items() if k not in a or a[k] in ('body posts','workholding')}
    base={k:q for k,q in D.items()if k.startswith(('J24_boss','stay_1_','stay_-1_','stay_M5','foot_M4','spacer_'))or k in ['Y_plate','T_plate']}
    bench={k:q for k,q in D.items()if k.startswith(('bench_M6','saddle_M3','cable_'))}
    drive={k:q for k,q in D.items()if a.get(k,'').startswith('vehicle')and k not in ('Y_plate','crown') and 'fork' not in k}
    cover={k:q for k,q in D.items()if m.get(k)=='guard'}
    for k,q in D.items():
        if k.startswith('stay_M5'):stage,pool,d,r,b,seat='offboard stays',base,-1,4.6,3.5,870.5
        elif k.startswith('foot_M4'):stage,pool,d,r,b,seat='offboard spacers',base,-1,3.8,2.7,869.5
        elif k.startswith('fork_M3'):stage,pool,d,r,b,seat='offboard fork',base|{j:v for j,v in D.items()if j.startswith('fork')},-1,3.1,2.3,862
        elif '-U24_neck'in k:stage,pool,d,r,b,seat='frame top',frame|base|{j:v for j,v in D.items()if j.startswith('fork')},1,4.8,2.75,871.5
        elif k.startswith('case_M4'):stage,pool,d,r,b,seat='drive feet',frame|base|drive,1,3.7,2.8,885
        elif k.startswith('bench_M6'):stage,pool,d,r,b,seat='grid',frame|base|bench,1,5.4,3.6,873
        elif k.startswith('saddle_M3'):stage,pool,d,r,b,seat='saddle',frame|base|bench,1,3,2.3,891.5
        elif k.startswith('upper_M4'):stage,pool,d,r,b,seat='upper plate',frame|base|bench|{'T_cap':D['T_cap']},1,3.8,2.8,976
        elif k.startswith('mount_M4'):stage,pool,d,r,b,seat='crown',{j:v for j,v in D.items()if not strip(j)},1,4.6,2.3,984.7
        elif k.startswith('outer_M3'):stage,pool,d,r,b,seat='cartridge outer',drive,1,3,2.15,975.2
        elif k.startswith('inner_M4'):stage,pool,d,r,b,seat='cartridge inner',drive,1,3.75,2.8,976
        elif k.startswith('K24_bridge'):stage,pool,d,r,b,seat='bridge before slip unit',drive,-1,2.04,1.48,874
        elif k.startswith('K24_brake_M4'):stage,pool,d,r,b,seat='front mount separate backplate',{j:v for j,v in D.items()if j.startswith('K24_brake')or j in ('K24_backplate','K24_SL09_body')},-1,3.75,2.8,873
        elif k.startswith('driver_M3'):stage,pool,d,r,b,seat='shaft before slip unit',drive,-1,3.1,2.15,897
        else:continue
        x,y,z,X,Y,Z=bb(q)
        x=(x+X)/2;y=(y+Y)/2
        def pin(t,T,R):return cz(x,y,*sorted([seat+d*t,seat+d*T]),R)
        for order,obs in [('stage',pool)]:
            for name,g in [('insert',pin(0,100 if stage in ('offboard stays','frame top','drive feet')else 28,r)),('extension',pin(0,125,b)),('handle',pin(125,220,15))]:
                hits=[]
                for j,v in obs.items():
                    if k==j or not overlap(bb(g),bb(v)):continue
                    h=vol(g.intersect(v))
                    if h>1e-4:hits.append((j,round(h,4)))
                rows.append(dict(build=build,id=k,step=stage,order=order,tool=name,hits=len(hits),objects=str(hits),release=0))
                if order=='stage'and hits:print(build,k,name,hits[:3])
    if build=='joint':
        # Alternative compact L-key envelope at 24 mm reach. Off-board only.
        obs=base|{j:v for j,v in D.items()if j.startswith('fork')}
        for x in [-7,7]:
            k='fork_M3_'+str(x//7)
            for deg in range(-45,46,5):
                arm=cq.Solid.makeCylinder(2.3,82,(x,-52,838),(0,1,0)).rotate((x,-52,838),(x,-52,840),deg)
                g=arm.fuse(cz(x,-52,838,862,2.3))
                hits=[]
                for j,v in obs.items():
                    if k==j or not overlap(bb(g),bb(v)):continue
                    h=vol(g.intersect(v))
                    if h>1e-4:hits.append((j,round(h,4)))
                rows.append(dict(build=build,id=k,step='offboard fork',order='short key',tool='heading '+str(deg),hits=len(hits),objects=str(hits),release=0))
save('sequence',rows)
print(len(rows),sum(r['hits']>0 and r['order']=='stage'for r in rows))
