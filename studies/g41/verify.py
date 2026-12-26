"""Check G41 data, sentinels, BOM and optionally both CAD exchange formats."""
import csv,sys,hashlib,io,zipfile,tempfile
from decimal import Decimal
from pathlib import Path
B=Path(__file__).resolve().parent
R=B/'results'
def rows(name):
    with (R/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
counts=dict(Cradle=96,Aperture=13,CenterSpace=13,Footing=56,anchor=40,approach=273,catch=96,center=174,
 contact=192,datum=48,endgroup=27,float=68,head=304,install=168,passive=1536,portal=18,prying=24,
 radial=448,reduced=202,registration=40,sequence=340,shoulder=9,stock=91,threads=30,trial=664,twist=72,
 **{'fit-stack':216,'foot-access':212,'foot-mass':56,'four-climb':128,'four-stop':4608,'nut-land':448,
    'plate-loss':12,'stop-summary':80,'two-reference':12,'passive-window':48})
assert set(counts)=={p.stem for p in R.glob('*.csv')}
for k,n in counts.items():
    r=rows(k)
    assert len(r)==n and all(v.get('release')=='0'and None not in v and None not in v.values()for v in r),k
for k,expected in [('approach',7),('install',0),('sequence',0),('contact',14),('float',40),
    ('head',30),('trial',10),('center',44),('reduced',2),('radial',112),('foot-access',12)]:
    assert sum(int(v['hits'])>0 for v in rows(k))==expected,k
assert all(int(t['hits'])==int(t['stage']=='blind socket controls')for t in rows('foot-access'))
assert all(t['stage']=='top bit' for t in rows('reduced')if int(t['hits']))
assert sum(float(t['collision'])>1e-5 for t in rows('nut-land'))==56
assert abs(sum(float(v['proxy_g']) for v in rows('stock'))-17689.4567)<.001
assert sum(v['length_mm']!='' for v in rows('stock'))==64
assert sum(int(v['fit'])for v in rows('fit-stack'))==32
assert sum(int(v['positive'])for v in rows('registration'))==13
assert abs(min(float(v['proof_margin'])for v in rows('anchor'))-908.23434)<.001
assert min(float(v['surplus'])for v in rows('prying'))<0
for v in rows('stop-summary'):
    match=[q for q in rows('four-stop')if all(q[k]==v[k]for k in ('lip_mm','mu','y','contact','fault'))]
    assert len(match)==int(v['total']) and sum(int(q['feasible'])for q in match)==int(v['balanced'])
for k in ('adhesion','yaw_balanced'):
    s=[t for t in rows('passive')if float(t['y'])==.05]
    assert sum(int(q[k])for q in s)==(741 if k=='adhesion'else 0)
assert min(float(t['no_slip_ceiling'])for t in rows('passive-window')if float(t['y'])==.05)<1.59
print(len(counts),'tables',sum(counts.values()),'data rows. Release flags clear.')
with (B/'comparison.csv').open()as f: buy=list(csv.DictReader(f))
assert all(v['canonical']=='EXCLUDED' and v['release']=='0'for v in buy)
cost=Decimal(0)
for r in buy:
    if r['extended_usd']!='TBD':
        assert r['source'].startswith('https://')
        assert Decimal(r['unit_usd'])*Decimal(r['buy'])==Decimal(r['extended_usd'])
        cost+=Decimal(r['extended_usd'])
assert cost==Decimal('762.83')
print(len(buy),'excluded groups, partial reference',cost,'USD')
assert hashlib.sha256((R/'Cradle.zip').read_bytes()).hexdigest()=='4002ec7b09bd00bfc012a7f04bbad13ea0e1030a37e2f8fd4da5076ade97e687' or '--regenerated' in sys.argv
for file in ('Cradle','CenterSpace','Aperture','Footing'):
    with zipfile.ZipFile(R/(file+'.zip'))as z:
        assert len(z.namelist())==2 and set(z.namelist())=={'assembly.brep','assembly.step'} and z.testzip() is None
        if '--readback' not in sys.argv:continue
        import cadquery as cq
        with tempfile.TemporaryDirectory() as folder:
            step=Path(folder)/'items.step'
            step.write_bytes(z.read('assembly.step'))
            b=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
            s=cq.importers.importStep(str(step)).val().Solids()
            for t,g,v in zip(rows(file),b,s,strict=True):
                for a in (g,v):
                    assert a.isValid()
                    assert abs(a.Volume()-float(t['volume']))<.010,(file,t['id'],a.Volume(),t['volume'])
                    bb=a.BoundingBox()
                    assert max(abs(c-float(d)) for c,d in zip((bb.xmin,bb.ymin,bb.zmin,bb.xmax,bb.ymax,bb.zmax),t['bounds'].split(),strict=True))<.002,t['id']
            print(file,len(b),'STEP and BREP solids OK',flush=True)
print('G41 digital review only. No physical release.')
