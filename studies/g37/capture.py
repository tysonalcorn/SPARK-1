"""Separate bench workholding and capture. Unpowered geometric study only."""
from common import *
v=stock()
entry=layer('entry')
stand=anchors()
rows=[]
new={}
items=[]
def add(k,q,m='6061 T6',rho=2.7):
    new[k]=single(q.clean())
    items.append(dict(id=k,spec=m,volume=round(q.Volume(),5),kg=round(q.Volume()*rho*1e-6,7)if rho else 'TBD',
                  bounds=' '.join('%.4f'%z for z in extent(q)),release=0))
for n,sign in [('R',-1),('L',1)]:
    # One-piece lower web, continuous up to X313. No bonded seam.
    for x in [363,519]:
        post=B(x-16,x+16,*sorted([sign*91,sign*133]),19.05,199)
        for y in [101*sign,123*sign]:
            stand.pop(f'tube_{x}_{y}')
            post=post.fuse(tube(x,y,17.15,9.475,183.75)).cut(tube(x,y,16,4.5,187))
        add(f'riser_{n}_{x}',post)
    k='cage_'+n
    add(k,entry[k].fuse(B(82,313,*sorted((sign*80,sign*103)),210,229)))
    stand[k]=new[k]
    gate='gate_'+n
    q=entry[gate].intersect(B(136,144,-75,75,220,290))
    for off in (-8,8):
        y=60*sign+off
        stem=cylinder((133,y,233.5),(1,0,0),2,3.01)
        stem=stem.fuse(cq.Solid.makeCone(1.4,2,1,(132,y,233.5),(1,0,0)))
        q=q.fuse(stem)
    add(gate,q,'7075 T651 proxy',2.81)
    v[gate]=new[gate]
pilots=[]
for n in 'LR':
    runner=v['runner_'+n]
    gate=v['gate_'+n]
    bolt=v['gatebolt_'+n]
    for bias in [0,.081,.15,.2,.25,.28,.29,.4]:
        for dx in [0,1,2,4]:
            for tilt in [0,.5]:
                a=gate.translate((dx,bias,0)).rotate((136+dx,0,233.5),(136+dx,1,233.5),tilt)
                z=collision(a,runner)
                pilots.append(dict(side=n,x=dx,y=bias,tilt=tilt,contact_mm3=round(z,7),
                    fixed_screw_mm3=round(collision(a,bolt),7) if dx==0 else '',release=0))
save(out/'pilots.csv',pilots)
# Separate fixed rail beneath the S35 tongue. Two seated aluminum pillars
# keyed to a thick test plate, through fasteners and accessible under nuts.
cap=B(317,566,-22,22,172,201.9)
bench=B(307,576,-52,52,-32,0)
for x in [350,530]:
    cap=cap.cut(tube(x,0,169,15.1,5),tube(x,0,170,5.5,35),tube(x,0,189,9.25,15))
    bench=bench.cut(tube(x,0,-2,15.1,3),tube(x,0,-33,5.5,35))
    post=tube(x,0,0,18.5,172).fuse(tube(x,0,-2,15,176)).cut(tube(x,0,-3,5.5,180))
    add('pillar_'+str(x),post)
    bolt=tube(x,0,-51,5,240).fuse(tube(x,0,189,8.135,10))
    add('span_'+str(x),bolt,'M10x240 head gauge',7.85)
    add('washer_'+str(x),tube(x,0,-34,10,2).cut(tube(x,0,-36,5.25,7)),'10.5x20x2 gauge',7.85)
    add('nut_'+str(x),tube(x,0,-45,10,11).cut(tube(x,0,-46,5,13)),'M10 prevailing nut reserve',7.85)
add('rest',cap)
add('ground',bench,'independent worktop boundary',0)
guide={k:q for k,q in new.items()if not k.startswith(('gate_','cage_','riser_'))}
print('gates and supports',flush=True)
# Reduced fork bolted to the guided transfer link. A fixed, trapped pin
# follows alternating 15 mm runs. No open side or free end in the track.
fork=entry['fork'].cut(B(211,260,-15,15,298,324))
strap=B(212,948,-25,25,298,310)
for x in [224,244]:
    fork=fork.cut(tube(x,0,287,3,13))
    strap=strap.cut(tube(x,0,297,3.3,15))
    add('tow_'+str(x),tube(x,0,290,3,20).fuse(tube(x,0,310,5.11,6)),'M6x20 gauge',7.85)
add('fork_tip',fork,'steel proxy',7.85)
r=4.5
a=694
for i in range(27):
    x=a-15*i
    y=8*(-1)**i
    pieces=[B(x-15,x,y-r,y+r,295,314),tube(x,y,296,r,17),tube(x-15,y,296,r,17)]
    if i<26:pieces.append(B(x-15-r,x-15+r,-8,8,295,314))
    strap=strap.cut(*pieces)
strap=strap.cut(tube(276,19,294,3.3,22))
add('serpentine',strap,'7075 T651 proxy',2.81)
# Fixed portal. Floating slot follower cannot lift free with both collars intact.
bridge=B(673,715,-42,42,0,322).cut(B(672,716,-32,32,296,312))
bridge=bridge.cut(B(671,716,-32,32,16,283))
bridge=bridge.fuse(B(673,715,-73,73,0,15))
table=B(647,1465,-96,96,-32,0)
for z in [283,312]:
    hole=B(689.7,698.3,-9,9,z-1,z+16)
    for y in [-9,9]:hole=hole.fuse(tube(694,y,z-1,4.3,16))
    bridge=bridge.cut(hole)
for y in [-60,60]:
    bridge=bridge.cut(tube(694,y,-1,5.5,20))
    table=table.cut(tube(694,y,-29,5,32))
    add('bridge_M10_'+str(y),tube(694,y,-25,5,40).fuse(tube(694,y,15,8.135,10)),'M10x40 anchor gauge',7.85)
for y in [-8,8]:bridge=bridge.cut(tube(a,y,318,8.2,8))
# Lock entirely forward of case and hood, outside the index lanes. The
# captive poppet has one cross-hole, above the load path, plus two keeper
# heights in the stationary barrel. Trim hidden pilot volumes at the cap.
def cross(z,r):
    return cylinder((681,9,z),(0,1,0),r,24)
bridge=bridge.fuse(tube(681,19,322,7.5,48))
bridge=bridge.cut(tube(681,19,279,3.25,100),tube(681,19,325,5.25,51),tube(681,19,362,5.5,12),cross(342,1.65))
top=tube(681,19,362,5.5,8).fuse(tube(681,19,370,7.5,13)).cut(tube(681,19,361,3.25,25),cross(376,1.65))
# Limit retraction to 34 mm. Poppet center increases 34 mm from 342 to 376.

p=tube(681,19,280,3,112).fuse(tube(681,19,326,5,2)).cut(cross(342,1.65))
p_hi=p.translate((0,0,34))
park_key=cross(342,1.5).fuse(cylinder((681,33,342),(0,1,0),3,4))
key_hi=park_key.translate((0,0,34))
add('portal',bridge)
add('barrel_cap',top,'thread and key envelope',7.85)
add('park_up',p_hi,'steel poppet',7.85)
add('cross_up',key_hi,'keeper gauge',7.85)
upper=tube(a,8,259,4,59).fuse(tube(a,8,318,8,7))
lower=tube(a,8,259,8,7).cut(tube(a,8,258,4,9))
add('follower',upper,'steel pin',7.85)
add('collar',lower,'thread lock envelope',7.85)
add('stage_boundary',table,'secondary external surface',0)
add('SLW_rail',B(760,1404,-37,37,269,285),'500 travel reserve',0)
add('SLW_slider',B(829.5,929.5,-37,37,285,298),'100 carriage reserve',0)
add('SLW_rotary',cylinder((1404,0,283),(1,0,0),32,77),'handwheel and clamp keep-out',0)
add('SLW_support',B(760,1404,-37,37,0,269),'stand keep-out, no load credit',0)
print('guide model complete',flush=True)
pallet={k:q for k,q in v.items()if k not in ['T8_L1_leaf']and not k.startswith('T9_L1_leaf_')}
reject={'gate_L','gate_R','gatebolt_L','gatebolt_R','stop_front_-1','stop_front_1'}
loose={r['id']for r in read(g/'results/carrier.csv')if r['scope']=='swap'}
drawn={k:q for k,q in new.items()if k in ['fork_tip','serpentine','SLW_slider']or k.startswith('tow_')}
drawn.update({k:entry[k] for k in ['pin','keeper','keeper_nut']})
exempt=set(drawn)|{'gate_L','gate_R','cage_L','cage_R','follower','collar'}
station={k:q for k,q in new.items() if k not in exempt}
station.update({k:q for k,q in stand.items()if not k.startswith('lock_M8_')})
station.update({k:entry[k] for k in entry if k.startswith(('lock_','front_','tongue'))})
pin0=upper.fuse(lower)
dock=pallet|station|drawn|{'follower':pin0}
screen('docked',station|drawn|{'follower':pin0},dock,rows)
# Tight inlet bands for the deeper ledge. Compare full axial insertion.
tools={}
for side in [-1,1]:
    tools[f'channel_{side}']=B(82,900,*sorted((side*80,side*103)),210,229)
    tools[f'lock_{side}']=cylinder((108.1,36*side,207.5),(1,0,0),4,495)
    tools[f'handle_{side}']=cylinder((603.1,36*side,207.5),(1,0,0),20,95)
screen('tool before draw mechanism',tools,pallet|{'tongue':entry['tongue']}|guide,rows,True)
screen('upper clearance',{'dock':B(647,1481,-96,96,0,438)},pallet,rows,True)
for side in [-1,1]:
    k='L'if side==1 else 'R'
    # Count only the original flange-free gripper geometry before withdrawal.
    probe=B(277,309,*sorted([45*side,77*side]),85,285)
    screen('gate exit',{k:probe},station|drawn,rows)
    screen('wrist off',{k:B(280,304,*sorted([48*side,185*side]),85,150)},station|drawn,rows)
    screen('gate draw',{k:B(136,304,*sorted([48*side,72*side]),228,282)},station|drawn,rows)
# Install anchors with long extensions and set column studs before cage.
anchored={k:q for k,q in station.items() if not k.startswith(('cage_','lock_'))}
for h in [-1,1]:
    for x in [334,559]:
        for y in [86*h,161*h]:
            key=f'mount_{x}_{y}'
            screen('base anchor tool',{key:tube(x,y,29.06,5,360)},station,rows,True)
            screen('base anchor head',{key:tube(x,y,29.06,8.135,326)},station,rows)
    for x in [363,519]:
        for y in [101*h,123*h]:
            key=f'stud_{x}_{y}'
            screen('riser before channel',{key:tube(x,y,226.1,7,240)},anchored,rows,True)
    for x in [337,543]:
        screen('channel tool',{str(x):tube(x,h*119,261.1,4,200)},station,rows,True)
# Deliberate order, separate bench bases below the channels before installing
# the risers or caps. Probe hand and tool volume in addition to screw axis.
site=pallet|{k:q for k,q in station.items() if k.startswith(('fixture_', 'mount_', 'sole_'))}
for h in [-1,1]:
    for x in [334,559]:
        for y in [86*h,161*h]:
            stud=f'mount_{x}_{y}'
            screen('feet first before cap',{stud:tube(x,y,29.06,8.135,130)},site,rows)
            screen('feet wrist before cap',{stud:tube(x,y,95,24,85)},site,rows)
    for x in [363,519]:
        for y in [101*h,123*h]:
            stud=f'stud_{x}_{y}'
            screen('post before cage',{stud:tube(x,y,226.1,7,235)},pallet|anchored,rows)
            screen('post wrist before cage',{stud:tube(x,y,297,22,98)},pallet|anchored,rows)
# Drawbar swept at fixed guide elevation, seated case descends on the tongue.
fixed={k:q for k,q in pallet.items() if k not in loose|reject}|station
def sweeps(d):
    return {k:box(extent(q)[:3],extent(q)[3:]+[405,0,0])for k,q in d.items()}
screen('guide axial sweep',sweeps(drawn),fixed,rows)
screen('primary blade bottom to rest',{'tongue':entry['tongue']},guide,rows,True)
save(out/'fit.csv',rows)
for r in rows:
    if r['hits']:print(r,flush=True)
save(out/'parts.csv',items)
# Slot seats and intermediate positions. Check local step boundaries, gate
# crossover while raised, attempted crossover when seated and one-step overrun.
track=[]
bar=new['serpentine']
for i in range(27):
    y=8*(-1)**i
    for m in [0,7.5,15,16]:
        q=bar.translate((15*i+m,0,0))
        pin=pin0.translate((0,y-8,0))
        j=collision(q,pin)
        track.append(dict(stage='axial',index=i,mm=m,y=y,pin_bar_mm3=round(j,6),
            pin_bridge_mm3=round(collision(pin,bridge),6),release=0))
    if i<26:
        for dy in [y,0,-y]:
            for lift in [0,6]:
                pin=pin0.translate((0,dy-8,lift))
                j=collision(bar.translate((15*i+15,0,0)),pin)
                track.append(dict(stage='lift'+str(lift),index=i,mm=15,y=dy,pin_bar_mm3=round(j,6),
                    pin_bridge_mm3=round(collision(pin,bridge),6),release=0))
save(out/'index.csv',track)
opts={}
for dx in [0,185,405]:
    code='initial' if dx==0 else 'loss' if dx==185 else 'received'
    move={k:q.translate((dx,0,0))for k,q in drawn.items()}
    shift=0 if dx==0 else -.5 if dx==185 else -.3
    case={k:pallet[k].translate((dx,0,shift))for k in sorted(loose)}
    
    scene=case|move|station|{k:new[k].translate((0,8*(-1)**min(dx//15,26)-8,0))for k in ['follower','collar']}
    scene.update({k:q for k,q in entry.items() if k.startswith(('arch_','liner_','runner_','heel_','rear_receiver','front_saddle'))})
    if dx==0:scene.update({k:v[k]for k in sorted(reject)})
    if dx==185:scene={k:q for k,q in scene.items()if not k.startswith(('lock_','tongue','front_-','front_1'))}
    if dx==405:
        scene.pop('park_up')
        scene.pop('cross_up')
        scene.update({'park_down':p,'cross_down':park_key})
    checks=[]
    screen(code,scene,scene,checks)
    save(out/(code+'.csv'),checks)
    for r in checks:
        if r['hits']: print(r,flush=True)
    opts[code]=scene
write_views(out,'capture',opts)

timing=[]
for dx in [0,185,390,404.69,404.71,405,405.29,405.31,410]:
    moved=bar.translate((dx,0,0))
    upper_x=max(extent(pallet[k])[3] for k in loose)+dx
    for dz in [0,.2,15,34]:
        pt=p.translate((0,0,dz))
        timing.append(dict(dx=dx,dz=dz,all_case_gap_x_mm=round(678-upper_x,4),
            plunger_vs_strap_mm3=round(collision(pt,moved),6),receive_key_vs_pin_mm3=round(collision(park_key,pt),6),
            stow_key_vs_pin_mm3=round(collision(key_hi,pt),6),
            pin_vs_barrel_mm3=round(collision(pt,bridge)+collision(pt,top),6),release=0))
save(out/'interlock.csv',timing)
