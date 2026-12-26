"""Read frozen S41 with the S40 interface. Add the new head comparison only if the exact archive is available."""
from fixture import *
slot=Log()
rows=[]
for key in a:
    if not key.endswith('_gusset'):continue
    stem=key[:-6]
    tag=stem.split('_')
    v=0 if tag[0]=='rib' else 1
    for label,way in [('wall',2),('rail',1-v)]:
        sk=stem+label+'_M5';nk=stem+label+'_nut'
        q=a[sk];n=a[nk]
        b=bb(q)
        c=bb(n)
        sign=1 if (b[way]+b[way+3])>(bb(a[key])[way]+bb(a[key])[way+3])else -1
        # Positive offset moves bolt and nut out from the inside corner.
        if label=='rail':
            sign=1 if tag[0]=='heel'else -1
            sign*=int(tag[3] if tag[0]=='rib'else tag[2])
        else:sign=1 if (int(tag[1])in [198,218]or (int(tag[1])==415 and tag[0]=='beam'))else -1
        for off in [-.10,-.05,0,.05,.10,.20,.25,.30]:
            t=np.eye(3)[way]*off*sign
            w=n.translate(tuple(t))
            rows.append(dict(station=sk,delta=off,land=w.distance(a[key]),collision=w.intersect(a[key]).Volume(),
                head_budget=10.65+off-(3.05+2.75+4.75),release=0))
        for dv in (-.15,-.12,.12,.15):
            u=tuple(np.eye(3)[v]*dv)
            slot.check('radial '+str(dv),{sk:q.translate(u),nk:n.translate(u)},omit(a,(sk,nk)))
save('nut-land',rows)
slot.finish('radial')
if len(sys.argv)>3:
    source=Path(sys.argv[3])
    assert h(source)=='4d9c4e8b2eb78cab5b657fd78bc69a706f3c643d47221206f41c01bbbb7291ad'
    with zipfile.ZipFile(source)as z:
        keys=z.read('order.txt').decode().splitlines()
        objs=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    q=dict(zip(keys,objs,strict=True))
    assert len(q)==1033 and set(keys[:331])==set(nominal())
    addition={k:q[k] for k in keys[331:]}
    assert len(addition)==702
    log=Log()
    log.check('L19 retained',f|table,addition)
    log.check('L19 tool',tools,addition)
    log.check('S41 bracket vs L19',{k:v for k,v in a.items()if k.endswith(('_M5','_gusset','_nut'))},addition)
    log.finish('head')
