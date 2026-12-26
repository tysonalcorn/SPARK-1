"""Mounted geometry comparison. Four accessible wings per beam, no strength or motion release."""
from vehicle import *
p=readorder(D/'coexistence.zip')
m={r['id']:r['group']for r in read(D/'spine-index.csv')}
ref={k:v for k,v in p.items()if not k.startswith('S43-')}
rails={k:v for k,v in p.items()if k.startswith('S43-')}
extra={};o=[]
for t in (-1,1):
    y=t*54;u,v=sorted([t*15.9,t*92.1])
    q=box(-86,u,877.7,86,v,892.4).fuse(box(-43,u,868.5,43,v,877.7)).clean().cut(cyl(0,0,860,906,62))
    for a,b in product((-30,30),(24*t,84*t)):
        q=q.cut(cyl(a,b,860,905,5.7))
    for a in [-77,-56,56,77]:
        j='S43-spine'+str(1 if a>0 else -1)
        rails[j]=rails[j].cut(cyl(a,y,860,879,5.7)).cut(cyl(a,y,864,870.50,9.8)).Solids()[0]
        q=q.cut(cyl(a,y,875,896,5))
        bolt=p['L20-stay_M5_1_1'].translate((a-76,y-111,0))
        extra['S43-M5x20_'+str(a)+'_'+str(y)]=bolt
    a=67*t
    q=q.cut(cyl(a,y,877,900,6.1))
    extra['S43-pin'+str(t)]=cyl(a,y,878.4,898.4,6)
    extra['S43-bridge'+str(t)]=q.Solids()[0]
z=ref.copy()
for k,v in (rails|extra).items():
    assert v.isValid()
    test(o,'installed',k,v,z)
    z[k]=v
    m[k]='cross-study'
for k,v in extra.items():
    if k.startswith('S43-M5x20'):
        a=bb(v);x,y=(a[:2]+a[3:5])/2
        rear={j:w for j,w in z.items()if j!=k}
        for d in [4.65,7.5]:
            test(o,'wing tool late '+str(d),k,cyl(x,y,640,865.49,d),rear)
            test(o,'wing offboard '+str(d),k,cyl(x,y,640,865.49,d),{j:w for j,w in rear.items()if j.startswith(('L20-','S43-'))})
        test(o,'wing feed offboard',k,cyl(x,y,765,870.49,8.72).fuse(cyl(x,y,860,890.50,5)),{j:w for j,w in rear.items()if j.startswith(('L20-','S43-'))})
for k,v in ref.items():
    if '_M5x16_'in k and 'U24_neck' in k:
        a=bb(v);x,y=(a[:2]+a[3:5])/2
        test(o,'post before head',k,cyl(x,y,874.26,1040,5),extra)
        test(o,'post handpiece before head',k,cyl(x,y,884,1100,15),extra)
    if k.startswith('L20-lower_M5'):
        a=bb(v);x,y=(a[:2]+a[3:5])/2
        test(o,'lower tool late',k,cyl(x,y,640,854.69,4.65),{j:w for j,w in z.items()if j!=k})
        test(o,'lower offboard',k,cyl(x,y,640,854.69,4.65),{j:w for j,w in z.items()if j!=k and j.startswith(('L20-','S43-'))})
save('bridge',o);counts(o)
hold=sum(x['hits']for x in o if x['stage']=='installed')
if not hold:
    save('paired-index',[dict(id=k,group=m[k],bounds=txt(bb(v)),mm3=round(v.Volume(),6),release=0)for k,v in z.items()])
    writezip(rails|extra,'bridge-detail')
    with tempfile.TemporaryDirectory()as t:
        d=Path(t)/'file.step';d.write_bytes(zipfile.ZipFile(D/'bridge-detail.zip').read('assembly.step'))
        for v,w in zip(cq.importers.importStep(str(d)).val().Solids(),list((rails|extra).values()),strict=True):
            assert v.isValid()and abs(v.Volume()-w.Volume())<.1 and max(abs(bb(v)-bb(w)))<.005
    bundle(z,'paired-body')
    print('reimported',len(z))
else:print('held',hold)

