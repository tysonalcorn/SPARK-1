"""X2 removable split bushings. Geometric withdrawal, opposed error controls."""
from common import *
sensor=Path(sys.argv[6])/'mounts.zip'
pin(sensor,'6700673848f4e74a7867cb293249e1c4d19b2372ff092f67c638c19895430bc3')
sensors=view(sensor,'parts')
assert len(sensors)==150
X=view(out/'benchX.zip','dock',[r['id']for r in read(out/'benchX.csv')])
assert len(X)==49
lid=X['lid']
repl={}
gaps=[]
tests=[]
for n,h in [('L',1),('R',-1)]:
    y=h*41
    blank=B(62,118,y-27,y+27,340,345)
    aperture=B(75,105,y-22,y+22,338,346)
    lid=lid.fuse(blank).cut(aperture)
    clamp=B(62,118,y-27,y+27,345,351).cut(tube(90,y,344,6.15,8),tube(90,y,346.8,9.3,2.4))
    seal=tube(90,y,340,5.95,12).fuse(tube(90,y,347,9,2)).cut(tube(90,y,339,5.2,14))
    for x in [67,113]:
        for dy in [-16,16]:
            lid=lid.cut(tube(x,y+dy,340,1.5,7))
            clamp=clamp.cut(tube(x,y+dy,344,1.75,8))
            repl[f'capScrew_{n}_{x}_{dy}']=tube(x,y+dy,341,1.5,10).fuse(tube(x,y+dy,351,2.85,3))
    for m,off in [('outer',1),('inner',-1)]:
        half=B(55,125,*sorted([y+.1*off,y+32*off]),338,354)
        repl[f'seal_{n}_{m}']=seal.intersect(half)
        repl[f'plate_{n}_{m}']=clamp.intersect(half)
    # The reserved exit is a hypothesis. No assumption of access to cells.
    arc=cq.Solid.makeTorus(36,5,(126,y,353),(0,1,0)).intersect(B(82,126,y-7,y+7,353,398))
    lead=tube(90,y,337.74,5,15.26).fuse(arc,cylinder((126,y,389),(1,0,0),5,20))
    repl['cable_'+n]=lead
    end=B(146,227.3,y-17.55,y+17.55,381.05,396.95)
    repl['plug_'+n]=end
    for probe in [0,3,4.44,4.46,6]:
        q=B(82.05,97.95,y-17.55+probe,y+17.55+probe,336,431)
        gaps.append(dict(side=n,offset_y=probe,old_mm3=round(collision(q,X['lid']),5),
                       new_mm3=round(collision(q,lid),5),clearance=round(lid.distance(q),6),
                       plug_in_reserve=round(collision(end,X['strain_'+str(h)])/end.Volume(),6),release=0))
repl['lid']=lid
repl={k:single(q.clean())for k,q in repl.items()}
new={k:q for k,q in X.items()if not k.startswith('strain_')}|repl
screen('new solids against assembly',repl,new,tests)
# Keep parked positions only for the X coupling. Panel omitted during service.
v=stock()
base=view(out/'revisionB.zip','initial',[r['id']for r in read(out/'revisionB.csv')if r['view']=='initial'])
extract={r['id'] for r in read(g/'results/carrier.csv')if r['scope']=='swap'}
fixed={k:q for k,q in (v|base).items()if k not in extract and k not in ['T8_L1_leaf','fork_tip','pin','keeper','keeper_nut',
      'SLW_slider','serpentine','tow_224','tow_244','stop_front_-1','stop_front_1']and
      not k.startswith(('T9_L1_leaf_', 'gate_', 'gatebolt_', 'front_1_', 'front_-1_'))}
fixed.update({k:q for k,q in X.items()if k.startswith(('arch_', 'liner_', 'cage_', 'runner_'))})
sweeps={}
for k,q in repl.items():
    b=extent(q)
    sweeps[k]=box(b[:3]-[0,0,.6],b[3:]+[405,0,0])
screen('straight against S35 fixture',sweeps,fixed,tests)
screen('straight against L12 patch',sweeps,sensors,tests,True)
save(out/'port-checks.csv',tests)
save(out/'port-passage.csv',gaps)
mass=[]
for k,q in repl.items():
    density=7.85 if k.startswith('capScrew')else 1.15 if k.startswith('seal')else None if k.startswith(('cable','plug'))else 2.70
    mass.append(dict(id=k,volume_mm3=round(q.Volume(),5),kg=round(q.Volume()*density*1e-6,7)if density else 'TBD',release=0))
save(out/'port-parts.csv',mass)
print('increment kg, excluding conductors',sum(r['kg']for r in mass if r['kg']!='TBD')-2.7e-6*X['lid'].Volume(),flush=True)
for r in tests:
    if r['hits']:print(r,flush=True)
write_views(out,'portsX2',{'docked':new})
