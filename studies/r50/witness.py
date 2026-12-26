"""Independent STEP and BREP interior witness for an omitted near-tangent overlap."""
from interface import *
from itertools import product
L=Path('../L25')
with zipfile.ZipFile(L/'alternative.zip')as a:
    order=a.read('order.txt').decode().splitlines()
    body=cq.Shape.importBrep(io.BytesIO(a.read('assembly.brep'))).Solids()
    chk=body[order.index('H9_CP_mast_choke_1')]
a=steplist(L/'bend.step')
b=cq.Shape.importBrep(str(L/'bend.brep')).Solids()
n=(L/'bend.txt').read_text().splitlines()
for name in ('bend_90_3.0','bend_90_5.25','bend_90_6.5'):
    stp=a[n.index(name)];nat=b[n.index(name)]
    print(name,'STEP,BREP valid',stp.isValid(),nat.isValid(),'volumes',round(stp.Volume(),4),round(nat.Volume(),4))
    # Search within the independent common solid from the native BREP version.
    h=max(chk.intersect(nat).Solids(),key=lambda s:s.Volume())
    m=bb(h)
    for f in product((.5,.25,.75,.1,.9),repeat=3):
        pt=tuple(m[i]+(m[i+3]-m[i])*f[i]for i in range(3))
        if all(t.isInside(pt,1e-6) for t in (chk,nat,stp)):
            print('common interior point mm',*(round(v,6)for v in pt))
            break
    else:
        print('sample points inconclusive')
