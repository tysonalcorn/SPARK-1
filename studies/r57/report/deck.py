from pathlib import Path
import zipfile,io,cadquery as cq,sys
p=Path(sys.argv[1])
with zipfile.ZipFile(p/'out/quad.zip')as f:
 shapes=dict(zip(f.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids(),strict=True))
for z in (236,320):
 b=cq.Solid.makeBox(570,520,z,(-285,-260,0))
 print('filled standard Poseidon envelope height mm',z)
 for k in ('pack_in_foam','U_foam','D_floor','U_floor','C30_crossmember'):
  print(k,round(sum(abs(i.Volume())for i in b.intersect(shapes[k]).Solids()),4))
print('Original parked host, screening prisms only. No supplier solid or mount assumed.')
