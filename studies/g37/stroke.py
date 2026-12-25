"""Independent assembly readback. Final retaining cross-pin and sampled CAD paths."""
from common import *
from math import asin,degrees
v=stock()
dock=view(out/'capture.zip','initial',[r['id']for r in read(out/'capture.csv')if r['view']=='initial'])
loose={r['id']for r in read(g/'results/carrier.csv')if r['scope']=='swap'}
tow={'pin','keeper','keeper_nut','fork_tip','tow_224','tow_244','serpentine','SLW_slider'}
# Revision of the guide keeps the detent collar down during axial transfer.
# Side cheeks machined with the portal. Pin head on +Y. Retainer details open.
x=694
axis=(0,1,0)
ear=dock['portal']
for y in [-35,35]:
    ear=ear.fuse(B(686,702,y-5,y+5,322,339))
ear=single(ear.cut(cylinder((x,-50,329),axis,3.25,100)).clean())
bolt=single(cylinder((x,-48,329),axis,3,89).fuse(cylinder((x,41,329),axis,5,5)).cut(
                 cylinder((688,-44,329),(1,0,0),1,12)))
cotter=cylinder((688,-44,329),(1,0,0),.9,12)
tool=cylinder((694,-48,329),axis,3,204)
guide={k:dock[k]for k in ['park_up','barrel_cap','cross_up','follower','collar','serpentine','stage_boundary']}
guide.update(portal=ear,axial_keep=bolt,cotter=cotter)
checks=[]
screen('axial assembly',guide,guide,checks)
for y in [-8,8]:
    for dz in [0,1,4.1,6]:
        pin=dock['follower'].translate((0,y-8,dz))
        screen(f'seat {y} lift {dz}',{'follower':pin},{'axial_keep':bolt},checks,True)
screen('rail keep removal',{'shaft':tool},{k:q for k,q in dock.items()if k!='portal'}|{'portal':ear},checks)
screen('cotter removal',{'leg':cylinder((688,-44,329),(1,0,0),.9,100)},
       {k:q for k,q in dock.items()if k!='portal'}|{'portal':ear,'axial_keep':bolt},checks)
save(out/'guard-checks.csv',checks)
write_views(out,'guard',{'retainer':guide})
print('guard',[(r['stage'],r['conflicts']) for r in checks if r['hits']],flush=True)
if '--guard-only' in sys.argv:raise SystemExit(0)
# B is the integrated correction. A remains reproducible as the adverse
# drawbar comparison. Same clamp and panel datum, lower bridge, extra pin float.
raw=dock['drawbar']
bar=raw.cut(tube(157,0,297,4.6,16))
for y in [-45,45]:
    bar=bar.cut(B(88,155,y-16,y+16,320,356))
    bar=bar.fuse(B(136,154,y-15,y+15,320,345), B(90,154,y-15,y+15,339,345),
                 B(90,108,y-15,y+15,344,357))
bar=single(bar.clean())
print('drawbar mass delta g',(bar.Volume()-raw.Volume())*.0027,flush=True)
dock.update(guide)
# Check all three actual new assemblies. Preserve the pin at the indexed
# position in each configuration, not just the as-docked pose.
revised={}
stages=[]
for code in ['initial','loss','received']:
    trial=view(out/'capture.zip',code,[r['id']for r in read(out/'capture.csv')if r['view']==code])
    shift={'initial':(0,0,0),'loss':(185,0,-.5),'received':(405,0,-.3)}[code]
    changes={'drawbar':bar.translate(shift),'portal':ear,'axial_keep':bolt,'cotter':cotter}
    trial.update(changes)
    screen(code,changes,trial,stages)
    revised[code]=trial
save(out/'merged.csv',stages)
write_views(out,'revisionB',revised)
dock.update(drawbar=bar)
reject={'gate_L','gate_R','gatebolt_L','gatebolt_R','stop_front_-1','stop_front_1'}
world={k:q for k,q in (v|dock).items() if k not in loose|tow|reject and k!='T8_L1_leaf' and not k.startswith('T9_L1_leaf_')}
# Drawbar and lead growth sensitivity, using the connector reserves only.
grow=[]
for n in ['face_-1','face_1']:
    b=extent(dock[n])
    for e in [0,4,6,7.05,8,10,15]:
        dims=np.array([0,e,e])
        a=box(b[:3]-dims,b[3:]+dims)
        for tag,d in [('A',raw),('B',bar)]:
            grow.append(dict(variant=tag,id=n,extra_mm=e,gap_mm=round(a.distance(d),5),
              common_mm3=round(collision(a,d),5),release=0))
save(out/'growth.csv',grow)
# Proposed 48 V case replaces the original battery only. Model no parallel
# installation, rewiring, electrical transition or new qualified enclosure.
w={k:q for k,q in (v|dock).items()if k not in ['A30','T8_L1_leaf']and not k.startswith('T9_L1_leaf_')}
other=[]
for allow in [0,4]:
    case=B(-108-allow,154+allow,-82.55-allow,82.55+allow,255-allow,333.74+allow)
    screen('proposed body envelope',{'N20_'+str(allow):case},w,other)
save(out/'N20.csv',other)
print('N20',other,flush=True)
poses=[]
for dz in [.3,.5,.6]:
    fixed=world.copy()
    if dz>.3:
        fixed={k:q for k,q in fixed.items() if not k.startswith(('lock_','tongue','front_-','front_1'))}
        for k in ['cage_L','cage_R']:
            fixed[k]=fixed[k].translate((0,0,.5-dz))
    # Cache the fixed scene, then add the actual trial tow hardware at each pose.
    body=Scene(fixed)
    for d in [0,13,35,75,115,140,149,150,151,152,153,154,185,405]:
        x=max(34,d-115)
        h=min(dz,(x-34)*.9/4)
        angle=degrees(asin((dz-h)/(135+d-x)))
        pairs={}
        draw={k:dock[k].translate((d,0,0))for k in sorted(tow)}
        mobile=Scene(draw)
        for k in sorted(loose):
            q=dock[k].translate((d,0,-h)).rotate((x,0,249-h),(x,1,249-h),angle)
            for scene in [body,mobile]:
                for item,t in scene.hits(q).items():pairs[k+'@'+item]=t
        old=raw.translate((d,0,-h)).rotate((x,0,249-h),(x,1,249-h),angle)
        before=collision(old,draw['pin'])
        actual=bar.translate((d,0,-h)).rotate((x,0,249-h),(x,1,249-h),angle)
        poses.append(dict(prior_pin_mm3=round(before,6),revised_pin_gap=round(actual.distance(draw['pin']),6),dx=d,loss=int(dz>.3),drop=dz,angle_deg=round(angle,8),moving=len(loose),against=len(fixed)+len(tow),
                         conflicts=len(pairs),mm3=round(sum(pairs.values()),8),parts=' '.join(pairs),release=0))
        if pairs:print(dz,d,pairs,flush=True)
save(out/'drop.csv',poses)
