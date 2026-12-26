"""Supplementary partial-failure recheck and service gauges, no device interfaces."""
from base import *
import tempfile
def step(file,keys):
 t=cq.importers.importStep(str(file)).val().Solids()
 assert len(keys)==len(t),(file,len(keys),len(t))
 lookup={}
 data=[]
 for s in t:
    x=s.Center();data.append((s,[x.x,x.y,x.z],s.Volume(),bb(s)))
 for q in keys:
    if 'bounds' in q:
       b=[float(q[i])for i in 'xyz']
       d,i=min((max(abs(x-y)for x,y in zip(c,b)),i)for i,(_,c,vol,w)in enumerate(data))
    else:
       b=list(map(float,q['aabb'].split()))
       d,i=min((max(abs(float(q['vol'])-vol)/vol,min(max(abs(x-y)for x,y in zip(w,b)),1) if not q['id'].endswith('tail')else 0),i)for i,(_,c,vol,w)in enumerate(data))
    assert d<.002,(d,q,data[i][1:])
    lookup[q['id']]=data.pop(i)[0]
 return lookup
with tempfile.TemporaryDirectory()as td:
 f=Path(td)/'gauge.step';f.write_bytes(z.read('eEE48-cassette.step'))
 legacy=step(f,rows('epayload'))
new=step(P/'D49.step',read(O/'D49.csv'))
old=dict(zip([a['id'] for a in rows('loaded_D')],cq.Shape.importBrep(io.BytesIO(z.read('loaded_D.brep'))).Solids()))
hit=[];log=[]
def test(name,group,against):
 count=0;ref=0
 for i,t in group.items():
    b=bb(t)
    for j,a in against.items():
        if not near(b,a[1]):continue
        ref+=1;volume=t.intersect(a[0]).Volume()
        if volume>.0001:count+=1;hit.append(dict(stage=name,moving=i,collision=j,mm3=volume))
 log.append(dict(stage=name,pairs=len(group)*len(against),refined=ref,collisions=count))
def cache(d):return {n:(t,bb(t))for n,t in d.items()}
contacts=set(t['target']for t in rows('eclash')if t['pass_id'].startswith('roll'))
assert contacts<=set(old)
against=cache({k:old[k]for k in contacts})
for dz in [.25,1.1]:
 for a in [-.35,.35]:
    for y in [0,160,240]:
        w={k:t.rotate((0,253,214),(1,253,214),a).translate((0,y,dz))for k,t in legacy.items()}
        test('known_'+str((dz,a,y)),w,against)
write('legacy',log)
v=scene('vehicle')
ignore={'D_sled','D_B30','D_XT60','D_SB50','D_tail'}|set(new)
keep={k:t for k,t in v.items() if k not in ignore}
# Keep latch and locking tabs installed until disconnection. Use rigid motion gauges, excluding leads.
cases=cache({k:t for k,t in (keep|new).items()if not k.startswith(('D_M4shell','D_aft_lid','D_fore_lid','tower_','M3_'))and k not in ['retaining_fork','pack_tail','load_tail','pack_side_half','load_side_half']})
for a in [0,12,30,45,60]:
 for b in ([0,8,20,30]if a>=30 else [0]):
    x={'pack':new['pack_side_half'].translate((0,a,0)),'load':new['load_side_half'].translate((0,a,-b))}
    test('unmate_'+str((a,b)),x,cases)
    if a>=30:
        test('sides_'+str((a,b)),{'jaw':box([144,210+a,254-b,194,230+a,336])},cases)
for n in ['D_AM','D_DC24']:
 carrier={k:v[k]for k in [n,n+'ends']}
 st=cache({k:t for k,t in v.items()if not k.startswith(('tower_',n))})
 for step in [1,20,50,100,175]:
    test('side_'+str((n,step)),{k:t.translate((0,step,0))for k,t in carrier.items()},st)
# Nominal 3 mm per face for U with matching corrections
u=box([-166.5,-320.5,220,134.5,-179.5,301])
parts={k:t.cut(u) for k,t in v.items()if k.startswith(('U_strap','U_upperpad'))}|{'U_foam':u}
test('U_pad',parts,cache({k:t for k,t in v.items()if k!='U_B30'and k not in parts}))
write('U49',[dict(id=k,aabb=raw(bb(t)),volume=t.Volume()) for k,t in parts.items()])
cq.exporters.export(cq.Compound.makeCompound(list(parts.values())),str(P/'U49.step'))
# D terminal lead bend trials with matched tangent x at foam and fixed wall. 16mm sleeve, vary R and move nominal lead origin to suit.
st=cache({k:t for k,t in (keep|new).items()if k!='pack_tail'})
for radius in [20,25,30,34]:
 a=cq.Solid.makeTorus(radius,8,(169-radius,220,336),(0,1,0)).intersect(box([169-radius,210,336,179,231,385]))
 a=a.fuse(cq.Solid.makeCylinder(8,34.5-radius,(134.5,220,336+radius),(1,0,0)))
 test('radius_'+str(radius),{'bend':a},st)
# Re-add puller and omitted posts, move aligned couplings with matching roll. Stationary locking block is adverse.
rcv=dict(list(old.items())[:31]);bench={};move={}
for k,t in rcv.items():
 if k.startswith('cap'):continue
 if k.startswith(('main','backup')):
    x=t.Center().x
    t=t.translate((((-25 if x>0 else 25)if k.startswith('main')else 0),0,-.25 if k.startswith('main')else -.35))
    if 'post'in k:t=t.intersect(box([-200,300,0,200,680,230]))
 if k in ['screw','index','lockcheck','crosshead','coupling-121','coupling89']:move[k]=t.translate((0,-61,0))
 else:bench[k]=t.translate((0,-60,0))
for i,(a,b,A,B)in enumerate([(-194,-183,-194,-174),(246,257,237,257)]):
 bench['capt'+str(i)]=box([a,295,195,b,545,226]).fuse(box([A,295,219.75,B,545,226]))
 for y in [325,500]:bench['leg'+str((i,y))]=box([a,y,0,b,y+24,195])
test('puller_seated',move,cache(new))
for a in [0,-.35,.35]:
 for dy in [0,85,240]:
    dz=1.0 if a else 0
    test('aligned_'+str((a,dy,dz)),{k:t.rotate((0,220,214),(1,220,214),a).translate((0,dy,dz)) for k,t in move.items()},cache(bench))
    if a:
        test('fixed_pull_'+str((a,dy,dz)),{k:t.translate((0,dy,0)) for k,t in move.items()},cache({k:t.rotate((0,220,214),(1,220,214),a).translate((0,dy,dz)) for k,t in (keep|new).items()if k.startswith(('D_strap','backing','D_bridge'))}))
write('access',log[12:]);write('obstructions',hit)
print('done',len(log),len(hit))
