"""R61 extra OEM test using original S55 and full reservations."""
import io,sys,zipfile,hashlib
from pathlib import Path
import cadquery as cq
p=Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='92c4a1561600693c2ccecd4d2abf2256331628766967460470d4a255ca75a4cd'
with zipfile.ZipFile(p) as z:
    names=z.read("order.txt").decode().splitlines()
    shapes=dict(zip(names,cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
assert len(shapes)==2471
cq.Shape._bool_op.__defaults__=(False,)
names='T8_L1_front_L T8_L1_front_R T8_L1_rear_L T8_L1_rear_R C30_post_L0 C30_post_L1 C30_post_R0 C30_post_R1 U24_web_L U24_web_R pack_in_foam U_foam D_aft_lid D_fore_lid U_fore_lid U_aft_S53'.split()
for label,L,W,H in [('X1',470,470,233),('W1',617,480,246),('W2',575,550,332),('Hermes',465,545,357)]:
    d=min(L,W)
    # Each base contains an inscribed square of side d. Use the common rectangle
    # from report/ARCHITECTURE.md, inset .05 mm per edge to avoid touch-only witnesses.
    lowx,highx=348-d+.05,-282+d-.05
    lowy,highy=283-d+.05,-346.7+d-.05
    region=cq.Solid.makeBox(highx-lowx,highy-lowy,H-.1,(lowx,lowy,.05))
    n=0
    for k in names:
        z=shapes[k].intersect(region)
        if not z.Solids() or z.Volume()<.01:continue
        q=max(z.Solids(),key=lambda t:t.Volume())
        vertex=min(q.Vertices(),key=lambda v:max(abs(v.X-33),abs(v.Y+31.85)))
        print(label,k,'overlap mm3',round(z.Volume(),4),'vertex',*[round(v,4) for v in vertex.toTuple()])
        n+=1
    print(label,n,'of',len(names),'necessarily intersect the assumed full reservation at every yaw and translation')
