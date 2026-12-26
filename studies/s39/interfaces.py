"""Cross-check the stand against L16. Patch only the controller and the guide on the separate vehicle envelope."""
from core import *
cache,me,head,station,whole=map(Path,sys.argv[1:])
checks=[]; inputs=[]
def lock(path,label):
    inputs.append(dict(item=label,digest=h(path)))
    return path
p=readin(D/'parts.csv',D/'Fixture39.zip')
s=read(D/'parts.csv')
frm={i['id']:p[i['id']]for i in s if i['group']in ['frame','bracket']}
module={i['id']:p[i['id']]for i in s if i['group']in ['carrier','controller']}
fix=read(lock(head/'hardware.csv','L16 hardware'))
load=cq.Shape.importBrep(str(lock(head/'fixture.brep','L16 fixture'))).Solids()
assert len(load)==len(fix)==20
for v,r in zip(load,fix):
    assert np.max(np.abs(bb(v)-np.array(r['bounds'].split(),float)))<.002
    test(checks,'L16 directly on stand',r['id'],v,p)
    if r['id'].startswith('anchor'):
        c=(bb(v)[:3]+bb(v)[3:])/2
        test(checks,'L16 major cylinder',r['id'],cyl(*c[:2],847,865,5),frm)
        test(checks,'L16 supporting annulus OD7',r['id'],cyl(*c[:2],847,865,7),frm)
assert h(whole/'Fixed38.zip')=='b18a3c9ff0a009982ceebab67d4fe868433f578750303fe4fd9400860a87c0e5'
q=readin(whole/'combined.csv',whole/'Fixed38.zip')
new=read(lock(me/'saddle39.csv','G39 guide'))
assert len(new)==10
geo=zipfile.ZipFile(lock(me/'saddle39.zip','G39 guide archive'))
raw=cq.Shape.importBrep(io.BytesIO(geo.read(next(a for a in geo.namelist()if a.endswith('.brep'))))).Solids()
assert len(raw)==10
M={k['id']:s for k,s in zip(new,raw)}
for k,v in zip(new,raw):assert np.max(abs(bb(v)-np.fromstring(k['bounds'],sep=' ')))<.002
def faces(file,name):
    prefix=lock(me/(file+'.csv'),file+' table')
    bodies=data(lock(me/(file+'.zip'),file+' archive'),name)
    refs=[r for r in read(prefix) if r['view']==name]
    assert len(refs)==len(bodies)
    for r,b in zip(refs,bodies):assert np.max(abs(bb(b)-np.fromstring(r['bounds'],sep=' ')))<.002
    return {r['id']:v for r,v in zip(refs,bodies)}
off=faces('forward39','parts')
M['saddle']=off.pop('saddle')
ext=faces('jaws39','external')
delta=read(lock(me/'guide-delta.csv','G39 replacement list'))
for r in delta:
    if r['action']=='remove':q.pop(r['id'])
S=[k for k in q if k.startswith(('F38_','D38_'))or k in ('C38_ctrl','C38_plate')]
assert len(S)==30 and len(module)==32
for k in S:q.pop(k)
assert not (M.keys()&q.keys())and not (module.keys()&q.keys())
stationpath=lock(station/'station.brep','EE38 disconnected station as used for EE39')
assert h(stationpath)=='b8300cdba57073097154eda2590f4d057650c0e91bc29e66ed6e96ba66076199'
st=read(lock(station/'station.csv','EE38 stationary items'))
v=cq.Shape.importBrep(str(stationpath)).Solids()
es={r['id']:part for r,part in zip(st,v)}
for k,part in {**M,**module}.items():
    test(checks,'guide and controller',k,part,q)
    test(checks,'against station separately',k,part,es)
    q[k]=part
# Independent second sweep of an adversarial pilot offset and breaker obstruction without the live harness.
for k in ['yoke39']:
    for dz in [0,-4,-50,-52.7,-53,-70,-110]:
        test(checks,'late guide versus breaker',str(dz),M[k].translate((0,0,dz)),es)
# Cable clearance includes the final horizontal segment irrespective of the shape of the lower leg.
for i in [-1,1]:
    for rear in [131,136]:
        leg=rod((-rear,33*i,477),(1,0,0),4.2,rear-90)
        test(checks,'last leg across pull',f'{i} {rear}',leg,{'size gauge stroke':box(-412,-101,432,8,111,534)})
# The bridge and two tongues are a service trial, not a pack withdrawal.
assert len(q)==2343
trial={i:w for i,w in q.items()if i not in ('branch_1','branch_-1','yoke39')and not i.startswith(('through_','lug_'))and not name(i)}
trial.update(es);trial.update(ext)
tray={'yoke39':M['yoke39'],'blade1':off.pop('blade1'),'blade-1':off.pop('blade-1')}
trial.update(off)
steps=[]
for dx,dz in [(0,z)for z in (0,-.5,-2,-5,-10,-15,-20,-25,-26,-26.5)]+[(x,-26.5)for x in range(0,241,5)]:
    for k,v in tray.items():test(steps,'bridge only',k+str((dx,dz)),v.translate((dx,0,dz)),trial)
test(steps,'front hull','bridge',box(155,-43,179.2,419,43,205.5),trial)
save('front',steps)
assert not sum(int(r['hits']) for r in steps)
save('combined',[dict(id=k,bounds=txt(bb(v)),source='S39 controller'if k in module else 'G39 fixed' if k in M else 'S38b unchanged',release=0)for k,v in q.items()])
b=io.BytesIO()
cq.Compound.makeCompound(list(q.values())).exportBrep(b)
with zipfile.ZipFile(D/'parked.zip','w')as bundle:
    bundle.writestr(zipfile.ZipInfo('assembly.brep',(2026,1,1,0,0,0)),b.getvalue(),compress_type=8)
del b
assert len(readin(D/'combined.csv',D/'parked.zip'))==2343
print('full model and service',len(q),len(steps),flush=True)
# Reservation exports only. Body S38b minus 30 controller rows, minus 6 guide rows, plus 42. No head move.
items=read(D/'basis.csv')
retired=set(S)|{r['id']for r in delta if r['action']=='remove'}
plan=[dict(action='withdraw',source='S38b',id=r['id'],bounds=r['bounds'],release=0)for r in items if r['id']in retired]
for src,group in [('S39',module),('G39',M)]:
    plan.extend(dict(action='candidate',source=src,id=k,bounds=txt(bb(v)),release=0)for k,v in group.items())
assert len(plan)==78
save('replacement',plan)
save('interface',checks)
save('inputs',inputs)
print('head, body, station',len(checks),len(q),len(es))
# Keep only the 42 original changed solids in the combination exchange.
writezip({**module,**M},'change-set')
with tempfile.TemporaryDirectory()as d:
    for filename,n in [('change-set',42),('Fixture39',331)]:
        target=zipfile.ZipFile(D/(filename+'.zip')).extract('assembly.step',d)
        parts=cq.importers.importStep(str(target)).val().Solids()
        assert len(parts)==n and all(v.isValid()for v in parts)
        seq=list(({**module,**M}if n==42 else p).values())
        compares=[]
        for i,(a,b)in enumerate(zip(parts,seq)):
            compares.append(dict(index=i+1,bounds_diff=float(np.max(abs(bb(a)-bb(b)))),volume_diff_mm3=abs(a.Volume()-b.Volume()),rel=abs(a.Volume()/b.Volume()-1)))
        save(filename+'-step',compares)
        print('STEP worst',*[max(r[t] for r in compares)for t in ('volume_diff_mm3','bounds_diff','rel')])
        assert all(r['bounds_diff']<.01 and (r['volume_diff_mm3']<.06 or r['rel']<.0001) for r in compares)
        print('STEP',filename,n,flush=True)
