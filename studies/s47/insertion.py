"""Digital check of a later energy option against the added wide shear stops. No selection."""
from common import *
A=load((out/'S47.zip').read_bytes())
rows=read(Path('parts/payload.csv').read_bytes())
P=dict(zip([r['id'] for r in rows],cq.importers.importStep('parts/EE48-cassette.step').val().Solids(),strict=True))
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
for r in rows:
 t=P[r['id']];bb=Bnd_Box();BRepBndLib.AddOptimal_s(t.wrapped,bb,False,False)
 if max(abs(a-b) for a,b in zip(bb.Get(),map(float,r['bounds'].split())))>.002:print('bound',r['id'],bb.Get())
 assert math.dist(t.Center().toTuple(),[float(r[i])for i in 'xyz'])<.002,r['id']
for r in read(Path('parts/cart_mass.csv').read_bytes()):
 if r['id'].startswith('D'):A.pop(r['id'])
assert not A.keys()&P.keys()
verify(A|P,P,'EE48-seat')
dogs={k:t for k,t in A.items() if k.startswith('D')and k.endswith('_dog')}
assert len(dogs)==2
K=P.copy(); R=[]
for state in ['stock','floor','both']:
 if state!='stock':
  k='floor'if state=='floor'else 'base_pad'
  for x in (-47,47):K[k]=K[k].cut(cq.Solid.makeBox(24,19,16,(x-12,325,209)))
  assert len(K[k].Solids())==1
 for j,t in dogs.items():
  for dz in (0,.5,1.1,2,3,4,6,8.5,11):
   g=t.translate((0,0,dz))
   for k in ['floor','base_pad','body_plus_2_per_face']:
    v=common(g,K[k])if near(bbox(g),bbox(K[k]))else 0
    R.append([state,j,k,dz,v,int(v>.001),0])
save(out/'EE48-rejected.zip',{**dogs,**{k:K[k]for k in ('floor','base_pad','body_plus_2_per_face')}})
wr('EE48-lift','relief key obstacle dz_mm mm3 hit release',R)
print([r for r in R if r[-2]][:4])
