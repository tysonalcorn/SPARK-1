"""External rotation screen. Rigid components only, no safety rating."""
from neck import *
D=unpack('joint'); B=unpack('bench')
r={m['id']:m['group'] for m in csv.DictReader(open('L21-mass.csv'))}
mr={k['id']:k['scope']for k in csv.DictReader(open('mass.csv'))}
upper={k:q for k,q in D.items() if r.get(k)=='upper' or k=='crown' or k.startswith('split')}
F={k:q for k,q in D.items()if k not in mr or mr[k]=='body posts'}
def test(a,k,q):
    v=vol(q)
    if v>.0001:print('conflict',a,k,v)
    tests.append(dict(test=a,id=k,volume=v,release=0))
tests=[]
g=cz(0,0,977,1225,204)
for k,q in upper.items():
    x,y,z,X,Y,Z=bb(q)
    if math.hypot(max(abs(x),abs(X)),max(abs(y),abs(Y)))>204:test('R204',k,q.cut(g))
for k,q in F.items():
    if bb(q)[5]>=977:test('R209',k,q.intersect(cz(0,0,977,1225,209)))
save('yaw-edge',tests)
# Exact cylinder radii for protruding bolt heads. The shorter crest terminates below the hardware.
lip=[];flat=980.7
for k,v in upper.items():
    x,y,z,X,Y,Z=bb(v)
    if k.startswith('split') or z>=flat-1e-4:continue
    cx0=(x+X)/2;cy0=(y+Y)/2;a=math.hypot(cx0,cy0)
    rad=max(X-x,Y-y)/2
    assert abs((X-x)-(Y-y))<1e-4 and .5<rad<3,(k,bb(v))
    # Bound the whole shank and head by their enclosing cylinder.
    gap=z-975.6
    lip.append(dict(id=k,minz=z,R=a,r=rad,radial=gap,release=0))
save('lip',lip)
gap=min(x['radial']for x in lip)
print('upper',len(upper),'below crown',len(lip),gap)

# Across all yaws, larger edge radii cannot touch closer to the centre. Compute rotationally symmetric bounds.
rows=[]
for idx,yaw in enumerate(list(range(0,1441,2))+list(range(1440,-1441,-2))+list(range(-1440,1,2))):
 d=math.radians((yaw+22.5)%45-22.5)
 bolt=math.sqrt(23**2+51.5**2-2*23*51.5*math.cos(d))-3.55-2.84
 rows.append(dict(index=idx,yaw=yaw,rimZ=gap,flat=980.7-975.6,upper_axial=980.7-979.7,lower_axial=976-974.8,hook_overlap=44.3-39.4,hook_radial=45.5-44.3,neck_radial=39.4-37.9,bolts=bolt,release=0))
save('turns',rows)
rows=[]
# Rounded horizontal entry into table M6 axes from inboard, opposed to failed conservative square-corner sweeps
for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
 x,y=u*62.5,v*112.5
 pool={k:s for k,s in B.items() if k.startswith(('J24_boss','stay_M5','bench_M6','saddle_M3','foot_M4','spacer_'))or k in ('T_plate','cable_rest','cable_keeper','grid')}
 for r0 in [5.4,6.1,6.8]:
    q=cz(x,y,880,911,r0).fuse(cz(x-53*u,y,880,911,r0),box(*sorted((x-53*u,x)),y-r0,y+r0,880,911)).clean()
    hits=[]
    for k,b in pool.items():
        if overlap(bb(q),bb(b)):
            h=vol(q.intersect(b))
            if h>1e-5:hits.append((k,round(h,6)))
    rows.append(dict(i=i,diam=2*r0,hits=len(hits),detail=str(hits),release=0))
save('capsule',rows);print(rows)
# Validate the housing shoulder clearance to a full OD brake hub and the open barrel. Allow cable bends as packed.
g=read('route24')
data=[]
for dz in (0,0.3,1,2,3,5):
 H=ring(20,43,900,907+dz)
 for k,v in g.items():
    if k.startswith('motor'):
        data.append(dict(dz=dz,id=k,clash=vol(H.intersect(v)),distance=H.distance(v),release=0))
save('hub',data)
