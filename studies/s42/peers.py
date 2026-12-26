"""Separate peer geometry challenges. Input G41, L19 and EE41 archives in that order."""
from model import *
from collections import Counter
files=[];out=[]
def load(p,n,v):
    a=Path(p)
    assert h(a)==v,n
    z=zipfile.ZipFile(a)
    files.append(dict(peer=n,file=a.name,sha256=v,items=len(z.namelist()),release=0))
    return z
g,l,e=[load(p,n,v)for p,n,v in zip(sys.argv[1:],['G41','L19','EE41'],[
'945a8d8f1d6f1f5208367fa0bce4766e393c8aa8fc7ced64d73f604b588e0078',
'7b281afe966d7d966584a2f0bd09af999d00729c67052f0a3aa4a8eab754969f',
'3e407c2a73d9e660bb6a7550ecae8698f26fd1b0e7f50395e1c0fa231f312c1c'],strict=True)]
def csvread(z,n):return list(csv.DictReader(io.StringIO(z.read(n).decode())))
def sub(z,n):
    x=zipfile.ZipFile(io.BytesIO(z.read(n+'.zip')))
    a=cq.Shape.importBrep(io.BytesIO(x.read('assembly.brep'))).Solids()
    labels=x.read('order.txt').decode().splitlines()if 'order.txt'in x.namelist()else [b['id']for b in csvread(z,n+'.csv')]
    return dict(zip(labels,a,strict=True))
prefix='studies/g41/results/'
c=sub(g,prefix+'Cradle')
f=sub(g,prefix+'Footing')
assert l.read('peers/Cradle.zip')==g.read(prefix+'Cradle.zip') and l.read('peers/tower.zip')==(src/'tower.zip').read_bytes()
w=sub(l,'integrated')
j=sub(l,'G41-trial')
a=t|c
assert len(c)==96 and len(a)==443 and len(j)==1137 and len(w)==1033 and len(f)==56
assert all(k in j and max(abs(bb(v)-bb(j[k])))<1e-4 and abs(v.Volume()-j[k].Volume())<.001 for k,v in a.items())
for k,v in list(w.items())[331:]:test(out,'W vs cradle',k,v,c)
for k,v in list(j.items())[-40:]:test(out,'C at nominal seat',k,v,{n:d for n,d in j.items()if k!=n})
for k,v in only(j,'under_').items():
    for d in (-4.5,-1,1,4.5):
        test(out,'C lower shoe translation '+str(abs(d)),k+' '+str(d),v.translate((d,0,0)),a)
for k,v in only(j,'AMF').items():
    test(out,'C jack upward 0.10',k,v.translate((0,0,.10)),{'crown':j['L_crown_plate']})
print('L19 labels',list(j)[-10:],flush=True)
# Compare the three inert station poses ONLY. No live route, no union, no order release.
prefix='hardware/electrical/ee41/peer/'
for pose in ('inert','open','parked'):
    idx=[r for r in csvread(e,prefix+'states.csv')if r['state']==pose]
    with tempfile.TemporaryDirectory()as tmp:
        file=Path(tmp)/'pose.step'
        file.write_bytes(e.read(prefix+pose+'.step'))
        m=cq.importers.importStep(str(file)).val().Solids()
        assert all(abs(v.Volume()-float(r['mm3']))<.01 for v,r in zip(m,idx,strict=True))
    for x,n in [(-1,'back'),(1,'front')]:
        table=readin(D/(n+'.csv'),D/(n+'.zip'))
        for r,v in zip(idx,m):
            test(out,'EE41 '+pose+' on '+n+' comparison',r['id'],v,table)
    for r,v in zip(idx,m):
        test(out,'EE41 '+pose+' vs common and foot',r['id'],v,a|f)
        test(out,'EE41 '+pose+' isolated vs L19 additions',r['id'],v,{k:b for k,b in j.items()if k not in a})
save('peer-index',files)
save('peer-fit',out)
for tag in sorted(set(t['stage']for t in out)):
    rows=[r for r in out if r['stage']==tag]
    print(tag,len(rows),sum(r['hits']for r in rows))

