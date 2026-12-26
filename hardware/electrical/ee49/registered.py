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

for a in [-.35,.35]:
 for y in [0,160,240]:
    w={k:t.rotate((0,253,214),(1,253,214),a).translate((0,y+.25,1.1))for k,t in legacy.items()}
    test('registered_legacy_'+str((a,y)),w,against)
# Lift the workshop nut block by 1 mm on two hard shim gauges. Loaded travel is level only.
rcv=dict(list(old.items())[:31])
motion=['screw','index','crosshead','lockcheck','coupling-121','coupling89']
move={k:t.translate((0,-61,0))for k,t in rcv.items()if k in motion}
anchors={k:t.translate((0,-60,0))for k,t in rcv.items()if k.startswith('anchor')}
shim={n.replace('anchor','shim'):box([bb(t)[0],578,240,bb(t)[3],600,241])for n,t in anchors.items()}
station=anchors|shim|{'block':rcv['block'].translate((0,-60,1))}
cq.exporters.export(cq.Compound.makeCompound(list((station|{k:t.translate((0,0,1))for k,t in move.items()}).values())),str(P/'registration.step'))
write('registration',[dict(id=k,bounds=raw(bb(t)),mm3=t.Volume())for k,t in (station|{k:t.translate((0,0,1))for k,t in move.items()}).items()])
for y in [0,85,240]:
 for a in [0,-.025,.025,-.05,.05,-.10,.10,-.35,.35]:
    w={k:t.rotate((0,220,214),(1,220,214),a).translate((0,y,1))for k,t in move.items()}
    test('shim_'+str((y,a)),w,cache(station))
v=scene('vehicle')
# Focused collision recheck over known D shell obstructions with lids removed. AABB pruned before OCC.
bounds={q['id']:list(map(float,q['bounds'].split())) for q in rows('vehicle')}
def subset(bounds0,omit):
 return {k:(v[k],a)for k,a in bounds.items()if not k.startswith(omit)and near(a,bounds0)}
keep=subset([-140,160,370,190,470,475],('tower_','D_AM','D_M4shell','D_fore_lid','D_aft_lid'))
for p in [0,1,20,50,100,175]:
 test('lower_lids_off_'+str(p),{k:v[k].translate((0,p,0))for k in ['D_AM','D_AMends']},keep)
for p in [0,8,16,20,24,30]:
 test('fixed_mouth_'+str(p),{'load':new['load_side_half'].translate((0,0,-p))},cache({k:t for k,t in new.items()if k not in ['load_tail','load_side_half','retaining_fork']and not k.startswith('M3_')}))
# Bracket alignment tolerance. Use 0.25 mm or thicker enlargement all sides around mated connector only.
for r in [.25,.5,1,1.5]:
 test('slop_'+str(r),{'larger_pair':box([150-r,210-r,254-r,188+r,230+r,336+r])},cache({k:new[k]for k in ['backing','retaining_fork']}))
write('registered',log);write('registration_hits',hit)
print('registered',len(log),len(hit))
