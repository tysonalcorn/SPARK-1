"""R60 B36 variant. Run on the full L36 archive, including B36.zip."""
import math,sys,zipfile,io,csv,hashlib
from pathlib import Path
import cadquery as cq
p=Path(sys.argv[1])
cq.Shape._bool_op.__defaults__=(False,)
with zipfile.ZipFile(p/'B36.zip')as z:
    names=z.read('order.txt').decode().splitlines()
    model=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    assert len(names)==len(model)==2474
    t=model[names.index('S5_cap_175')]
    F=model[names.index('R9_fore_cap')]
    A=model[names.index('R9_aft_cap')]
print('B36 head, screw gauge vol mm3',round(t.Volume(),5))
for dz in (-1.5,0,1.5):
    best=min((t.rotate((0,0,0),(0,0,1),i/10).translate((0,0,dz)).distance(q),i/10,k)for q,k in [(A,'aft'),(F,'fore')]for i in range(800,1101,5))
    print('Z',dz,'nominal dY swept min mm, angle, mate',round(best[0],5),best[1],best[2])
    for slip in (3.,3.5,4.5):
        cases=[]
        for q,k in ((A,'aft'),(F,'fore')):
            for i in range(800,1101,5):
                cap=t.rotate((0,0,0),(0,0,1),i/10).translate((0,-slip,dz))
                cases.append((cap.distance(q),-cap.intersect(q).Volume()if cap.distance(q)<.0001 else 0,i/10,k))
        h=min(cases)
        print('Y',-slip,'minimum gap mm or overlap mm3 and angle',round(h[0],5),round(-h[1],5),h[2],h[3])

