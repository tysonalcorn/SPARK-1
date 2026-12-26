"""Direct rigid wheel and walking beam witness. Pass the original assembly ZIPs, not a site survey. Requires CadQuery 2.7."""
import cadquery as cq
import zipfile, math, io, sys
from pathlib import Path

def geometry(p):
    with zipfile.ZipFile(p) as z:
        keys=z.read('order.txt').decode().splitlines()
        a=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
        return dict(zip(keys,a,strict=True))
for p in map(Path,sys.argv[1:]):
    parts=geometry(p)
    beam=parts['B53_arm']
    assert beam.isValid()
    print(p.name,len(parts),'solids; B53_arm %.5f mm3'%beam.Volume())
    for sign in (1,-1):
        wheel=parts['LF_tread' if sign==1 else 'LB_tread']
        b=wheel.BoundingBox()
        assert max(abs(b.xlen-140),abs(b.zlen-140),abs(b.ylen-44),abs(b.zmin))<1.e-4
        x=sign*(b.xmin+b.xmax)/2
        # At distance 40.5 between axle and riser all driven treads are still on the lower flat.
        # For a 12.70 mm rise first rigid high edge contact is at 40.208 mm (approx).
        gap=31.75
        shift=x+40.5
        assert 40.5>max(gap, math.sqrt(140*12.7-12.7**2))
        vol=[]
        for h in (6.35,12.70):
            landing=cq.Solid.makeBox(250,700,300+h,cq.Vector(shift if sign==1 else -shift-250,-350,-300))
            v=beam.intersect(landing).Volume()
            vol.append(v)
            assert wheel.intersect(landing).Volume()<1.e-5
            assert all(landing.intersect(r).Volume()<1.e-5 for k,r in parts.items() if 'HTH' in k or 'TR622102' in k)
            print('  end',sign,'axle %.1f mm from lip, height %.2f mm, tire %.4f mm clear, beam overlap %.5f mm3'%(40.5,h,wheel.distance(landing),v))
        assert vol[0]<1.e-5 and abs(vol[1]-113.4)<1.e-3
print('One sufficient counterexample for each end. No inferred safe approach at lesser heights.')

