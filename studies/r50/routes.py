"""R42 radial run near centerline only. Physical fit unresolved."""
from interface import *
L=Path('../L25')
cq.Shape._bool_op.__defaults__=(False,)
with zipfile.ZipFile(L/'alternative.zip') as z:
    D=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
assert len(D)==2024
routes=steplist(L/'bend.step')
native=cq.Shape.importBrep(str(L/'bend.brep')).Solids()
ids=(L/'bend.txt').read_text().splitlines()
assert len(routes)==len(ids)==12
B={n:bb(q)for n,q in D.items()}
for a,n,b in zip(routes,ids,native,strict=True):
    v=bb(a)
    hit=[j for j in D if near(B[j],v,1e-5)and common(D[j],a)>1e-5]
    q=next(r for r in rows(L/'entry.csv')if r['id']==n)
    print(n,len(hit),sorted(hit))
    hc=[j for j in D if near(B[j],v,1e-5)and common(D[j],b)>1e-5]
    print('Native gauge',len(hc),'vs stored',q['clashes'],'STEP changed',sorted(set(hc)^set(hit)))
    for j in sorted(set(hc)^set(hit)):
        print('  ',j,'native mm3, STEP mm3, STEP shifted ±0.001 mm in Y',*[round(common(D[j],w),5)for w in [b,a,a.translate((0,-.001,0)),a.translate((0,.001,0))]])
    assert bool(hit)==bool(hc)==bool(int(q['clashes']))
    # Restrict offset check to largest lateral run.
    if n in ['bend_0_6.5','bend_180_6.5']:
        limits=[(j,round(a.distance(D[j]),4))for j in D if near(B[j],v,-2)]
        print('nearest',sorted(limits,key=lambda x:x[1])[:4])

