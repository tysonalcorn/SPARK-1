from neck import *
# Full held-in panels with registration offsets at the critical start and during outward translation.
A=unpack('joint');G=unpack('shield');B=unpack('bench')
def hits(obs,q):
 o=[]
 for k,v in obs.items():
    if not overlap(bb(q),bb(v)):continue
    a=vol(q.intersect(v))
    if a>1e-4:o.append((k,round(a,5)))
 return o
rows=[]
for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
 x,y=u*62.5,v*112.5
 obs={k:s for k,s in B.items() if k.startswith(('J24_boss','stay_M5','bench_M6','saddle_M3','foot_M4','spacer_'))or k in ('T_plate','cable_rest','cable_keeper','grid')}
 # entering on short leg. Body starts above bolt head. Index the hex in 60 degree strokes.
 for n in range(-60,61,5):
    q=cz(0,0,879,906,3.20).fuse(cx(-3.2,122,0,902,3.2))
    a=math.degrees(math.atan2(y,x))+n
    h=hits(obs,rz(q,a).translate((x,y,0)))
    rows.append(dict(i=i,delta=n,heading=a,n=len(h),who=str(h),release=0))
save('key',rows);print('key',[(i,[x['delta']for x in rows if x['n']and x['i']==i])for i in range(4)])
rows=[]
for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
 door=G['J24_door'+str(i)]
 pool={k:q for k,q in A.items()if bb(q)[2]<978 and bb(q)[5]>916 and k!='J24_door'+str(i)and not k in ('J24_M4_%d_2'%i,'J24_M4_%d_3'%i)}
 pool={k:q for k,q in pool.items() if math.hypot(max(abs(bb(q)[0]),abs(bb(q)[3])),max(abs(bb(q)[1]),abs(bb(q)[4])))>118}
 for dx,dy,dz,tilt in [(2,.45,.45,.12),(4,.45,.45,.12),(12,.45,.45,.12),(40,.45,.45,.12),(80,.45,.45,.12),(140,.45,.45,.12),(210,.45,.45,.12),(320,.45,.45,.12),(2,1.25,1.5,.2),(40,1.25,1.5,.2)]:
    for wy,wz in product([1,-1],repeat=2):
        p=(u*76,v*111,923.8)
        q=door.rotate(p,(p[0]+1,p[1],p[2]),wz*tilt).rotate(p,(p[0],p[1],p[2]+1),wy*tilt)
        h=hits(pool,q.translate((u*dx,dy*wy,dz*wz)))
        rows.append(dict(i=i,x=u*dx,y=dy*wy,z=dz*wz,tilt=tilt,n=len(h),who=str(h),release=0))
 save('drift',rows)
 print('drift',i,sum(r['n']>0 and r['tilt']==.12 for r in rows),sum(r['n']>0 for r in rows))
