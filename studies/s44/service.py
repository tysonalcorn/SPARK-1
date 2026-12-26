# SPDX-License-Identifier: MIT
"""Static CAD and adverse geometry only. No connection, removal or hardware release."""
from model import *
import itertools
def lot(name):return {k:v for k,v in N.items() if meta[k]['lot']==name}
A=lot('cassette')
Q=lot('protected volume')
K=lot('keeper')
T=R|{k:v for k,v in N.items() if meta[k]['lot'] not in ('guide','cover','cassette','keeper','protected volume')}
F=T|lot('guide')
floor=bb(A['cassette_floor'])
rail=bb(N['runner_L'])
D=500
checks=[];detail=[]
def check(tag,key,v,obs,what='solid'):
    before=len(detail)
    bad=hits(v,key,obs,tag,detail)
    checks.append(dict(stage=tag,body=key,gauge=what,bounds=fmt(bb(v)),scene=len(obs),boolean_pairs=len(detail)-before,overlaps=len(bad),witnesses=' '.join(bad),release=0))
    return bad
def sweep(q,dx):
    """Solid sweep for a prism parallel to X. Validate the section before extension."""
    x=bb(q)[0];L=bb(q)[3]-x
    faces=[f for f in q.Faces() if abs(bb(f)[0]-x)<1e-5 and abs(bb(f)[3]-x)<1e-5]
    assert len(faces)==1,(x,L)
    f=faces[0]
    assert abs(f.Area()*L-q.Volume())<1e-4
    return cq.Solid.extrudeLinear(f.outerWire(),f.innerWires(),(dx+L,0,0))
# All cover parts removed by a separate study. Every later step requires independent blocking.
for k,q in K.items():
    a=bb(q)
    if 'M5' in k:
        check('1 keeper release',k,b(*a[:3],a[3]+70,*a[4:]),{**T,**A,**Q},'conservative M5 pull, mating parts excluded')
        check('1 keeper release',k+' driver',drill(224,(a[1]+a[4])/2,(a[2]+a[5])/2,10,140),{**F,**Q,**A},'10 mm driver stem only')
    else:
        check('2 bars off',k,b(*a[:3],a[3]+120,*a[4:]),{**F,**Q,**A},'keeper bounding sweep')
for k,q in {**A,**Q}.items():
    check('3 translate +500',k,sweep(q,D),F,'continuous prism')
# Two halves separate along Y. Model each half as the entire reserved half-envelope.
a=bb(Q['SB120_space'])
for s in (-1,1):
    for t in (0,11.2,22.4,35):
        y,Y=sides(0,a[4]+t,s)
        check('1a connector',f'half {s} spread {t}',b(a[0],y,a[2],a[3],Y,a[5]),{**F,**K,**A},'one shell grows from midplane, opposite shifts also')
    y,Y=sides(a[4],a[4]+20,s)
    check('1a connector',f'lead {s}',b(a[0],y,a[2],a[3],Y,a[5]),{**F,**K,**A},'20mm straight adjacent exit only')
# Load bench projections, no claim of actual support. Carrier fully out at 500.
for s in (-1,1):
    check('0 bench',f'shoe {s}',band(216,44,217,725,76,241,s),{**F,**A,**K,**Q},'24-deep rail space with cover off')
    check('4 receiver error',f'shoe {s} high',band(216,44,217,725,76,241.1,s),{'moving floor':sweep(A['cassette_floor'],D)},'0.10 mm proud receiver')
# Adverse cassette yaw and pitch are discrete, rigid. Rotation about floor centroid on guide plane.
O=((floor[0]+floor[3])/2,0,floor[2])
for axis,angle in [('yaw',.4),('yaw',.65),('pitch',.25),('roll',.65)]:
    p={'pitch':(O[0],1,O[2]),'yaw':(O[0],0,O[2]+1),'roll':(O[0]+1,0,O[2])}[axis]
    for sign in (-1,1):
        for k in ('top','cheek_-1','cheek_1','back','cassette_floor'):
            u=A[k].rotate(O,p,sign*angle).translate((30,0,0))
            check('4 '+axis+' '+str(angle*sign),k,u,F,'30mm offset, adverse rigid rotation')
# Bare pack comparisons all referenced to rear and foot contacts, vertical Z is catalog H.
packCases=[
 ('B60',300,175,150,12.5,2880),('B60_plus1_case_sensitivity',301,176,151,12.5,2880),
 ('N40_metric_max',299,169,144,11.1,1920),('N40_EE44',300,171,144,11.1,1920),
 ('N25_metric_max',264,202,84,6.8,1200),('N30_metric_max',263,234,83,8.1,1440)]
comp=[]
for name,L,W,H,m,E in packCases:
    y,z=-W/2,247.5
    v=b(-100,y,z,L-100,-y,z+H)
    obs={**F,**K,**A,**Q};del obs['B60_volume']
    bad=check('5 case comparison',name,v,obs,'bare supported face gauge')
    comp.append(dict(name=name,x=L,y=W,z=H,kg=m,Wh=E,side_liner_mm=(176-W)/2,top_liner_mm=150.5-H,front_pad_mm=300-L,inner_case_span_Y_mm=186,overlap_count=len(bad),release=0))
    # Test EE44 aft orientation in S44 coordinates only, no EE hardware imported.
for n,x,y,z in [('N25',220,282,102),('N40',191,320,164),('B60',195,320,170)]:
    check('6 alternate EE44 rotated',n,b(40-x,-y/2,376,40,y/2,376+z),T,'guarded envelope, no cassette or old pack')
outcsv('service_cases',comp)
for r in checks:
    if r['overlaps']:print(r['stage'],r['body'],r['overlaps'],r['witnesses'][:100])
print('checks',len(checks),len(detail))
# Horizontal support projections only. Dynamic component reference masses do not establish actual CG.
def gravity(parts):
    grams=sum(meta[k]['g']for k in parts)
    cg=tuple(sum(v.Center().toTuple()[j]*meta[k]['g']for k,v in parts.items())/grams for j in range(3))
    return grams/1000,cg
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def hull(points):
    p=sorted(set(points));edge=[]
    for seq in [p,p[::-1]]:
        half=[]
        for v in seq:
            while len(half)>=2 and cross(half[-2],half[-1],v)<=0:half.pop()
            half.append(v)
        edge+=half[:-1]
    return edge
def margin(edge,pt):
    return min(cross(a,b,pt)/math.dist(a,b) for a,b in zip(edge,edge[1:]+edge[:1]))
planes={'R':(-107,210,-76,-44),'L':(-107,210,44,76),'r':(216,725,-76,-44),'l':(216,725,44,76)}
assert abs(rail[3]-210)<1e-4 and abs(rail[1]-44)<1e-4 and abs(rail[4]-76)<1e-4
support=[];events=[];loads=[]
for name,parts in [('sleeve_plus_pack',A),('including_breakout',A|Q)]:
    m,(x,y,z)=gravity(parts);W=m*9.80665
    neutral=rail[3]-x
    print(name,m,(x,y,z),'edge at',neutral,'weight',W)
    events.append(dict(case=name,kg=m,gravity_N=W,x0=x,y0=y,z0=z,receiver_first_possible_after=216-floor[3],bare_neutral=neutral,bare_neutral_CG10=neutral-10,loss_overlap=rail[3]-floor[0],release=0))
    for dx in (0,12,50,100,neutral-10,neutral,200,317,500):
        # Simple support axes bracket reactions if ALL load stayed on vehicle. Rear negative = hold-down.
        for ax in [0,10]:
            for factor in (1,2):
                X=x+dx+ax
                front=factor*W*(X+62)/124
                rear=factor*W-front
                if X<=210+1e-5:
                    loads.append(dict(case=name,dx=dx,cg_challenge_mm=ax,load_factor=factor,front_pair_N=front,rear_pair_N=rear,
                       net_rear_tie_down_N=max(0,-rear),end_section_Nm=max(0,X-62)*factor*W/1000,
                       missing_one_runner_roll_Nm=factor*W*44/1000,release=0))
    for dx in range(D+1):
        for active in ('RL','RLrl','Lrl','Rrl','RLr','RLl','Rr','Ll','Rl','Lr'):
            pts=[]
            for key in active:
                xlo,xhi,ylo,yhi=planes[key]
                lo=max(xlo,floor[0]+dx);hi=min(xhi,floor[3]+dx)
                if hi>lo+1e-6:pts+=list(itertools.product((lo,hi),(ylo,yhi)))
            polygon=hull(pts)
            nom=margin(polygon,(x+dx,y))if polygon else None
            challenge=min(margin(polygon,(x+dx+a,y+b))for a,b in itertools.product((-10,10),(-5,5)))if polygon else None
            if dx%10==0 or dx in (11,12,317,318,math.floor(neutral),math.ceil(neutral),math.floor(neutral)-10,math.ceil(neutral)-10):
                support.append(dict(case=name,dx=dx,active=active,contacts=len(polygon),nom_mm=None if nom is None else round(nom,5),adverse_mm=None if challenge is None else round(challenge,5),release=0))
outcsv('service_support',support);outcsv('service_events',events);outcsv('service_reaction',loads)
# Unsupported axial translation even with sleeve held. Covers, connection and both bars removed.
for k in ('B60_volume',):
    obs=F|A;del obs[k]
    check('8 pack escape',k,sweep(A[k],D),obs,'carrier fixed, bars and cable proxy removed')
# Actual connector 2 x 63.5 long. One half moving full 22.4 leaves it clear of other nose.
# Conservative mated reservation width and height applied to each moving half.
for s in (-1,1):
    for d in (0,11.2,22.4):
        # Leading nose of each half at -11.2 in its outward coordinate when fully mated.
        t0,t1=sides(-11.2,52.3+d,s)
        check('7 spread connector',f'half {s} at {d}',b(230,t0,301,258,t1,352),{**F,**K,**A,**{k:v for k,v in Q.items()if k!='SB120_space'}},'full shell length, opposed pair omitted')
outcsv('service_fit',checks)
if detail:outcsv('service_intersections',detail)
print('final',len(checks),len(detail))
