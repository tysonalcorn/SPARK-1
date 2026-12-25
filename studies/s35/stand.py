"""Workshop base blocks and independent anchored catches. Study only."""
from baseline import *
R=Path(sys.argv[6])
pin(R/'register.csv','4b8ee2dae8a87d8053a044bf97d2f66001bc6e60060459e789dcac18ec2a08e0')
pin(R/'mounts.zip','7351a80409cd6729b384fd636b7e82b68186b0f3d4d78bd9e79e53b29b7cc6a9')
with zipfile.ZipFile(R/'mounts.zip')as z:
    sensor=dict(zip(z.read('parts.txt').decode().splitlines(),unzip(R/'mounts.zip','parts.brep'),strict=True))
items=read(R/'register.csv')
for k in items:
    if k['replaces']:del body[k['replaces']]
assert not set(body)&set(sensor)
body.update(sensor)
assert len(body)==2161
write('sensor-state.csv',[dict(id=k,bounds=fmt(bbox(v)),release=0) for k,v in body.items()])
st={}
data=[]
probes=[]
def put(k,q,m,rho):
    q=q.clean()
    assert q.isValid() and len(q.Solids())==1,k
    st[k]=q.Solids()[0]
    data.append(dict(id=k,material=m,kg=round(mass(q,rho),6)if rho else 'TBD',bounds=fmt(bbox(q)),release=0))
for s,n in ((-1,'R'),(1,'L')):
    def sideblock(a,b,u,v,z,Z):return B(a,b,*sorted((s*u,s*v)),z,Z)
    cap=external.pop('datum_C'+n)
    foot=sideblock(312,581,74,175.6,0,19.05)
    bench=sideblock(302,591,69,184,-32,0)
    for x in (363,519):
        for y0 in (101,123):
            y=s*y0
            k=f'{x}_{y}'
            # End pilots locate the column walls. Thru bores have independent relief.
            cap=cap.cut(cyl(x,y,198,9.65,3),cyl(x,y,199,4.5,35),cyl(x,y,218,7.5,12))
            foot=foot.cut(cyl(x,y,17.05,9.65,3),cyl(x,y,-1,4,21))
            bench=bench.cut(B(x-6,592,y-6,y+6,-6,1))
            pillar=cyl(x,y,17.05,9.525,183.95).cut(cyl(x,y,16,6.35,186))
            put('tube_'+k,pillar,'6061 extrusion',2.7)
            stud=cyl(x,y,-2,4,220).fuse(cyl(x,y,218,6.5,8)).cut(cyl(x,y,222,3.5,5))
            put('stud_'+k,stud,'M8x220 seat gauge',7.85)
            probes.append(('before rails',k,cyl(x,y,226.1,7,240)))
    for x in (334,559):
        for y0 in (86,161):
            y=s*y0
            k=f'{x}_{y}'
            foot=foot.cut(cyl(x,y,-1,5.5,21))
            bench=bench.cut(cyl(x,y,-24,5,25))
            bolt=cyl(x,y,-20.95,5,40).fuse(cyl(x,y,19.05,8.135,10)).cut(cyl(x,y,24,4.6,6))
            put('mount_'+k,bolt,'M10x40 seat gauge',7.85)
            probes.append(('anchor pull',k,cyl(x,y,29.06,9,52)))
            probes.append(('anchor wrist',k,cyl(x,y,97,23,70)))
    put('cap_'+n,cap,'6061 T6511',2.7)
    put('sole_'+n,foot,'1018',7.85)
    put('fixture_'+n,bench,'external test plate interface only',0)
write('anchor-items.csv',data)
test=[]
placed={k:v for k,v in body.items()if k not in panel}|external|shop|pull|st
bb={k:bbox(v)for k,v in (placed|body).items()}
def trial(mode,key,q,targets):
    a=bbox(q)
    close=[n for n in targets if overlap(a,bb[n])]
    hits=[]
    for n in sorted(close):
        target=body[n]if n in body else placed[n]
        count=sum(abs(v.Volume())for v in q.intersect(target).Solids())
        if count>1.e-5:hits.append(f'{n}={count:.6f}')
    test.append(dict(stage=mode,key=key,screened=len(targets),tested=len(close),hits=len(hits),detail=' '.join(hits),release=0))
seen=set()
for k,q in sensor.items():
    seen.add(k)
    trial('sensor other',k,q,set(body)-set(sensor))
    trial('sensor internal',k,q,set(sensor)-seen)
seen=set()
for k,q in st.items():
    seen.add(k)
    trial('installed stands',k,q,set(placed)-seen)
for mode,k,q in probes:
    trial(mode,k,q,set(st)if mode=='before rails' else set(placed))
for k in sorted(cargo|set(pull)):
    a=bb[k].copy();a[3]+=405;a[2]-=.5
    trial('extra 405 bound',k,box(a),set(st)|set(sensor))
for k,q in (external|shop|locks).items():
    trial('docked additions',k,q,set(sensor))
for group,objects in [('station',st),('cages',external)]:
    for k,q in objects.items():
        if k.startswith('fixture_'):continue
        a=bb[k].copy();a[3]+=450
        trial('installation corridor',k,box(a),set(body)-panel)
        if k in {'cage_L','cage_R'}:
            s=1 if k=='cage_L'else -1
            for name,x,u,v,z,Z in [('toe',82,80,103,229,248.5),('wall',140,96,103,229,344),
                ('rib',218,102,106,229,344),('lip',140,70,97,338,344),
                ('foot',313,96,133,229,253),('end',550,67,97,242,315)]:
                trial('split cage',k+name,B(x,1024,*sorted([s*u,s*v]),z,Z),set(body)-panel)
        if k.startswith('stud_'):
            # Only the 8 mm shank enters the bench. The larger head is 218 mm above it.
            x0,y0=(bb[k][0:2]+bb[k][3:5])/2
            trial('thread slots',k,B(x0-4,x0+454,y0-4,y0+4,-2,1),{'fixture_R','fixture_L'})
            trial('3mm lateral error',k,B(x0-4,x0+454,y0-1,y0+7,-2,1),{'fixture_R','fixture_L'})
write('stand-checks.csv',test)
for mode in sorted(set(r['stage'] for r in test)):
    group=[r for r in test if r['stage']==mode]
    print(mode,len(group),sum(r['tested']for r in group),[r['key']+r['detail'][:60] for r in group if r['hits']][:3],flush=True)
assembly=st|external|locks
write('anchor-ids.csv',[dict(index=i+1,id=k,bounds=fmt(bbox(q)),release=0)for i,(k,q)in enumerate(assembly.items())])
compound=cq.Compound.makeCompound(list(assembly.values()))
p=OUT/'anchors.step'
compound.exportStep(str(p))
import re
p.write_bytes(re.sub(rb"FILE_NAME\(.*?\);",b"FILE_NAME('SPARK-1 S35 supports','2026-12-25T00:00:00',('SPARK-1'),('SPARK-1'),'CadQuery','OCCT','');",p.read_bytes(),count=1,flags=re.S))
p.write_bytes(b'\n'.join(row.rstrip() for row in p.read_bytes().splitlines())+b'\n')
m=cq.importers.importStep(str(p)).val()
assert m.isValid() and len(m.Solids())==len(assembly)
print('reimport',len(assembly),'new catch structures kg',sum(float(r['kg']) for r in data if r['kg']!='TBD'))
