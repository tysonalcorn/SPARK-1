"""SPARK-1 G36. Independent datum and stationary capture study in mm.
Each disconnected support plane ends at a separate bench boundary.
No actual rated foundation or service release is implied.
"""
from pathlib import Path
import sys
g=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(g))
from cassette import *
study,_=input_data(Path(sys.argv[2]))
p=load()
orig,front,a=assemble(p,study)
parts,meta=build()
keys=lambda st:{k:q for k,q in parts.items()if meta[k][2]==st}
aux,small,trans=[keys(k) for k in ("fixed","swap","shop")]
stationary={k:v for k,v in a.items()if k!="A60_case"}|aux
complete=stationary|small
def scene(d):
    return Scene(d,bounds,(set(d)&set(bounds))-set(study)-set(front)-set(parts))
service={k:v for k,v in complete.items() if k not in LEAF}|{k:v for k,v in trans.items() if k!='support'}
out=Path(sys.argv[3])
out.mkdir(exist_ok=False,parents=True)
dock={}
new={}
labels={}
gauges=[]
def add(gp,k,q,scope,mat='steel proxy',rho=7.85):
    q=single(q.clean())
    gp[k]=q
    labels[k]=(scope,mat,rho)
    return q
def SH(p,axis,d,length):
    # Maximum circumscribed head proxy, no internal hex geometry.
    hd={4:7.22,6:10.22,8:13.27}[d]
    return C(tuple(np.array(p)-np.array(axis)*length),axis,d/2,length).fuse(C(p,axis,hd/2,d))
def drill(q,x,y,z,d,h):
    return q.cut(C((x,y,z),(0,0,1),d/2,h))
def caprow(gp,id,x,y,z,d,length,scope):
    add(gp,id,SH((x,y,z),(0,0,1),d,length),scope,f'M{d}x{length} seat')
    gauges.append((id,C((x,y,z+d),(0,0,1),{4:2.4,6:3.5,8:4.5}[d],100),
                   C((x,y,z),(0,0,1),{4:3.61,6:5.11,8:6.635}[d],110)))
# Counterbored feet independent of rear hoop.
for s,n in [(-1,'R'),(1,'L')]:
    y=s*60
    rail=study['runner_'+n]
    pad=B(-108,-78,y-9,y+9,239,249)
    for x in [-101,-85]:
        pad=drill(drill(pad,x,y,238,4.5,12),x,y,244.5,8,6)
        rail=drill(rail,x,y,230,4,10)
        caprow(new,f'heel_M4_{n}_{-x}',x,y,244.5,4,12,'vehicle')
    add(new,'runner_'+n,rail,'vehicle','7075-T651 proxy',2.81)
    add(new,'heel_'+n,pad,'vehicle','7075-T651 proxy',2.81)
# Keys installed with the module on the bench. Bolt thread envelope only.
for s in [-1,1]:
    x=28*s
    k='arch_'+str(s)
    l='liner_'+str(s)
    hoop=aux[k]
    insert=aux[l]
    # Toe bevel at return. End relief 0.9 over 4.
    ramp=cq.Workplane('XZ',origin=(0,94.5,0)).polyline([(x+6,249),(x+10,248.1),(x+11,248.1),(x+11,251),(x+6,251)]).close().extrude(189).val()
    insert=insert.cut(ramp)
    for side in [-1,1]:
        a=(0,side,0)
        key=f'liner_M4_{s}_{side}'
        hoop=hoop.cut(C((x,side*97,304),a,2,14)).cut(C((x,side*108,304),a,4,5))
        insert=insert.cut(C((x,side*94,304),a,2.3,6))
        add(new,key,SH((x,side*108,304),a,4,12),'vehicle','M4x12 seat')
        gauges.append((key,C((x,112*side,304),a,2.4,100),C((x,108*side,304),a,3.61,110)))
    add(new,k,hoop,'vehicle','7075 proxy',2.81)
    add(new,l,insert,'vehicle','guide proxy',1.1)
# Whole primary platform and independent left/right shoes on separate datums.
top=B(45,575,-40,40,229,248.7)
datum=B(313,580,-40,40,199,229)
for x in [329,399,467,557]:
    for y in [-23,23]:
        top=drill(drill(top,x,y,228,6.6,23),x,y,241.5,12,10)
        datum=drill(datum,x,y,207,6,24)
        caprow(dock,f'bed_M6_{y}_{x}',x,y,241.5,6,30,'A')
add(dock,'bed_A',top,'A')
add(dock,'datum_A',datum,'A-boundary','bench tap gauge',0)
# C tracks overlap the lid edge. Catch stops and two pins behind the floor.
cross={}
for s,n in [(-1,'R'),(1,'L')]:
    def blk(x,X,y,Y,z,Z):
        return B(x,X,*sorted((s*y,s*Y)),z,Z)
    track=blk(140,574,96,103,229,344).fuse(
          blk(82,574,80,103,229,248.5),blk(140,574,70,97,338,344),blk(218,574,102,106,229,344),blk(313,574,105,133,229,253),
          blk(555,571,67,97,242,315),blk(550,558,67,80,286,315))
    datum=blk(313,580,88,136,199,229)
    for x in [337,543]:
        y=119*s
        track=drill(track,x,y,228,9,27)
        datum=drill(datum,x,y,209,8,22)
        caprow(dock,f'cage_M8_{n}_{x}',x,y,253,8,40,'cage')
    axis=(0,s,0)
    p0=(281,s*106,277)
    bore=C((281,s*95,277),axis,4,13)
    add(dock,'cage_'+n,track.cut(bore).cut(C((157,s*95,283),axis,6,13)),'cage','6061-T6 proxy',2.7)
    add(dock,'datum_C'+n,datum,'cage-boundary','bench tap gauge',0)
    add(cross,'lock_M8_'+n,SH(p0,axis,8,30),'park','M8x30 stop')
stationary.update(new)
stationary2={k:v for k,v in stationary.items()if k not in LEAF}
loaded=stationary2|small
pull={k:v for k,v in trans.items()if k!='support'}
move=small|pull
gateparts=['gate_L','gate_R','gatebolt_L','gatebolt_R','stop_front_1','stop_front_-1']
opened={k:v for k,v in stationary2.items()if k not in gateparts}
def shift(dx,group):
    return {k:q.translate((dx,0,0))for k,q in group.items()}
obs=[]
def probe(sc,stage,k,q,expect=False):
    h=sc.hits(q,k)
    obs.append(dict(stage=stage,id=k,hits=len(h),obstructions=' '.join(sorted(h)),
                    volume_mm3=round(sum(h.values()),6),challenge=int(expect),release=0))
    if h:print(stage,k,h,flush=True)
si=scene(stationary|small)
for k,q in new.items():probe(si,'vehicle',k,q)
sr=scene(dock)
sh=scene(new)
for k,tool,tip in gauges:
    st=sr if k in dock else sh
    probe(st,'bench tool',k,tool)
    probe(st,'bench fastener path',k,tip)
docked=scene(loaded|dock|pull)
for k,q in (dock|pull).items():probe(docked,'docked',k,q)
entry=scene(loaded)
for k,q in dock.items():
    b=extent(q)
    if k in ['cage_L','cage_R']:
        s=1 if k.endswith('L')else -1
        for tag,r in [('footnose',B(82,1010,*sorted((s*80,s*103)),229,248.5)),('wall',B(140,1010,*sorted((s*96,s*103)),229,344)),('boss',B(218,1010,*sorted((s*102,s*106)),229,344)),
                      ('lip',B(140,1010,*sorted((s*70,s*97)),338,344)),
                      ('foot',B(313,1010,*sorted((s*96,s*133)),229,253)),
                      ('end',B(550,1010,*sorted((s*67,s*97)),242,315))]:
            probe(entry,'dock sweep',k+tag,r)
    else:
        probe(entry,'dock sweep',k,box(b[:3],b[3:]+np.array([410,0,0])))
sweep=scene(opened|dock)
for k,q in move.items():
    b=extent(q)
    if k=='drawbar':
        # The whole box falsely fills both upper corners. Split along Y.
        assert b[1]>=-94.0001 and b[4]<=94.0001 and b[0]>85 and b[3]<180 and b[2]>275 and b[5]<380
        for i,(lo,hi)in enumerate([(-94,-61),(-61,61),(61,94)]):
            mask=B(85,180,lo,hi,275,380)
            r=extent(q.intersect(mask))
            probe(sweep,'405 mm split bound',k+str(i),box(r[:3],r[3:]+np.array([405,0,0])))
        probe(sweep,'coarse box false alarm',k,box(b[:3],b[3:]+np.array([405,0,0])),True)
        continue
    probe(sweep,'405 mm travel bound',k,box(b[:3],b[3:]+np.array([405,0,0])))
for n,s in [('L',1),('R',-1)]:
    y=s*60
    probe(docked,'gate bit','gatebolt_'+n,C((142.6,y,233.5),(1,0,0),3,175))
    probe(sweep,'gate removal',n,B(136,304,y-12,y+12,228,282))
    probe(sweep,'gate drop',n,B(280,304,y-12,y+12,5,282))
    # Test lateral exit path after lowering, in front of fascia.
    probe(sweep,'gate pass',n,B(280,304,*sorted([48*s,185*s]),85,150))
    probe(sweep,'gate grip gauge',n,B(145,303,*sorted([45*s,77*s]),226,285))
    probe(sweep,'gate gripped drop',n,B(277,309,*sorted([45*s,77*s]),85,285))
parked=scene(opened|dock|shift(405,move)|cross)
for s,n in [(-1,'R'),(1,'L')]:
    key='lock_M8_'+n
    probe(parked,'cross stop',key,cross[key])
    probe(parked,'stop socket',key,C((281,114*s,277),(0,s,0),4.5,125))
    probe(parked,'stop head path',key,C((281,106*s,277),(0,s,0),6.635,130))
    probe(parked,'stop shank',key,C((281,76*s,277),(0,s,0),4,65))
    probe(scene({key:cross[key]}),'early cross lock',n,parts['floor'].translate((395,0,0)),True)
    # Hard travel limits based on floor or bolt. No credit for fork strength.
    probe(scene({key:cross[key]}),'rollback challenge',n,parts['floor'].translate((399,0,0)),True)
    probe(scene({'cage_'+n:dock['cage_'+n]}),'overrun challenge',n,parts['drawbar'].translate((410,0,0)),True)
kt=scene({k:v for k,v in (loaded|dock|pull).items()if k not in ['keeper','keeper_nut']})
probe(kt,'keeper tool','stem',C((157,-94,283),(0,1,0),1.5,106))
probe(kt,'keeper tool','driver',C((157,-94,283),(0,1,0),3,89.5))
probe(kt,'keeper tool','socket',C((157,4.5,283),(0,1,0),4.25,89.5))
for end,s in [('driver',-1),('socket',1)]:
    probe(kt,'extended transverse tool',end,C((157,90*s,283),(0,s,0),4.5,90))
free=scene({k:v for k,v in (loaded|dock|pull).items()if k not in ['keeper','keeper_nut','pin']})
probe(free,'pin entry','stem',C((157,0,276),(0,0,1),4,110))
probe(free,'pin entry','head',C((157,0,320),(0,0,1),7,70))
for s in [-1,1]:
    y=45*s
    dy,dz=(17.55,7.95)if s>0 else (10,5)
    probe(sr,'boot reserve',str(y),B(114,325,y-dy-3,y+dy+3,370-dz-3,370+dz+3))
for k in LEAF:
    probe(sr,'docked cover challenge',k,stationary[k].translate((140,0,0)),True)
for s in [-1,1]:
    k='liner_'+str(s)
    grip=scene({k2:q for k2,q in new.items()if k2.startswith('liner_M4_'+str(s)+'_')})
    for off in [-1,1]:
        probe(grip,'key displacement challenge',k,new[k].translate((off,0,0)),True)
for dg in [.10,.60]:
    for k in ['bed_A','cage_L','cage_R']:
        probe(scene(small),'bench high '+str(dg),k,dock[k].translate((0,0,dg)),dg>.1)
probe(scene(small),'prior high challenge','support',trans['support'].translate((0,0,.1)),True)
# Land the fork on the low end datum before inserting the M8 stop gauges.
for dz in [.2,.6]:
    for k,q in shift(405,move).items():
        # Test lowered travel endpoints against cage and stop hardware only.
        probe(scene({kk:q0 for kk,q0 in (dock|cross).items()if kk.startswith(('cage','lock'))}),
              'cage end low '+str(dz),k,q.translate((0,0,-dz)),dz>.5)
        if dz>.5:
            low={kk:q0.translate((0,0,-.1))for kk,q0 in (dock|cross).items()if kk.startswith(('cage','lock'))}
            probe(scene(low),'cage low datum',k,q.translate((0,0,-dz)))
save(out/'actions.csv',obs)
reg=[]
for k,q in (new|dock|cross).items():
    grp,sp,r=labels[k]
    v=q.Volume(1.e-7)
    reg.append(dict(id=k,scope=grp,spec=sp,volume_mm3=round(v,6),kg=round(v*r/1.e6,7)if r else '',
                    center=' '.join(f'{v:.5f}'for v in q.Center().toTuple()),
                    bounds=' '.join(f'{v:.5f}'for v in extent(q))))
save(out/'hardware.csv',reg)
local={k:v for k,v in stationary2.items()if k in set(aux)|set(front)|set(new)|set(gateparts)}
without={k:v for k,v in local.items()if k not in gateparts}
views={'at_dock':local|move|dock,'captured':without|{k:q.translate((405,0,-.3))for k,q in move.items()}|dock|cross,
       'core_loss':without|{k:q.translate((185,0,-.5))for k,q in move.items()}|{k:v for k,v in dock.items()if labels[k][0].split('-')[0]!='A'}}
write_views(out,'station',views)
