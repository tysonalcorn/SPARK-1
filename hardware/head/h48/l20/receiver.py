from shared import *
def baseline():
    g=Path(sys.argv[1]);s=Path(sys.argv[2])
    assert sha(g.read_bytes())=='945a8d8f1d6f1f5208367fa0bce4766e393c8aa8fc7ced64d73f604b588e0078'
    assert sha(s.read_bytes())=='39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91'
    def get(path,stem):
        with zipfile.ZipFile(path)as z:
            a=z.read(stem+'.csv')
            if stem.endswith('tower'):assert sha(a)==sha(Path('peers/tower.csv').read_bytes())
            if stem.endswith('Cradle'):assert sha(a)==sha(Path('peers/Cradle.csv').read_bytes())
            k=list(csv.DictReader(io.StringIO(a.decode())))
            with zipfile.ZipFile(io.BytesIO(z.read(stem+'.zip')))as r:
                u=cq.Shape.importBrep(io.BytesIO(r.read('assembly.brep'))).Solids()
        assert max(abs(x-y)for row,q in zip(k,u,strict=True)for x,y in zip(map(float,row['bounds'].split()),bb(q)))<.006
        return {r['id']:q for r,q in zip(k,u)}
    p=get(s,'studies/s41/results/tower')
    Q=[get(g,'studies/g41/results/'+name)for name in ['Cradle','Footing','Aperture','CenterSpace']]
    c,f,ap,cs=Q
    assert [len(t)for t in [p,c,f,ap,cs]]==[348,96,56,13,13]
    Y=p|c
    assert Y.keys()==F.keys()and max(abs(vol(q)-vol(F[k]))for k,q in Y.items())<.01
    Y={k:q for k,q in Y.items()if not k.startswith('land')}|f
    assert len(Y)==495
    export('receiver',Y)
    print('receiver',len(Y),'G41 inventory',sum(map(len,Q)),flush=True)
    with zipfile.ZipFile("integrated.zip")as z:
        old=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
    W=dict(list(old.items())[331:])
    r=[]
    for tag,pool in [('footed',Y),('Cradle',c),('Aperture',ap),('CenterSpace',cs)]:
        for k,q in W.items():
            for j,v in pool.items():
                if not overlap(bb(q),bb(v)):continue
                a=vol(q.intersect(v))
                if a>1e-5:r.append(dict(variant=tag,part=k,obstruction=j,mm3=round(a,6),release=0))
        print('old hits',tag,sum(i['variant']==tag for i in r),flush=True)
    save('old-hits',r)
if __name__=='__main__':baseline()
