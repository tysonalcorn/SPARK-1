"""Check alternative access in the actual installation order. Keep all late access failures."""
from core import *
with zipfile.ZipFile("G41-trial.zip")as z:
    D=dict(zip(z.read("order.txt").decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read("assembly.brep"))).Solids(),strict=True))
assert len(D)==1137
F,G,U,L=[dict(list(D.items())[a:b])for a,b in [(0,443),(443,507),(507,1097),(1097,1137)]]
A={k:q for k,q in L.items()if k.startswith(('shoe','AMF','block','under'))}
B={k:v for k,v in L.items()if k not in A}
o=[]
def test(k,stage,q,pool):
    hits=[j for j,v in pool.items()if overlap(bb(q),bb(v))and vol(q.intersect(v))>1e-5]
    o.append(dict(id=k,stage=stage,targets=len(pool),hits=len(hits),other=' '.join(hits),release=0))
    if hits: print(k,stage,hits[:4])
for k,q in L.items():
    x,y,z,X,Y,Z=bb(q)
    if k.startswith(('yoke_M5','shoe_M5')):
        test(k,'driver before crown',cz((x+X)/2,(y+Y)/2,Z,Z+120,3.5),F|L)
        test(k,'bolt insertion D9.2',cz((x+X)/2,(y+Y)/2,Z,Z+75,4.6),F|L)
    if k.startswith('seat_'):
        b=int(k[-2:])if '-' in k else 1
        r=box(x,X,y,Y,z,Z+150).cut(box(-16,16,*sym(b,135,153),864,1100))
        for dx in (0,-1,1):
            for dy in (-1,1):
                test(k,'notched seat descent shifted '+str((dx,dy)),r.translate((dx,dy,0)),F|A)
    if k.startswith('AMF'):
        test(k,'pre-crown D75 hand gauge',cz(0,(y+Y)/2,932,970,37.5),F|{j:v for j,v in L.items()if j!=k})
    if k.startswith('under_'):
        for dx in (-1,1):
            test(k,'blocked X shift '+str(dx*4.5),q.translate((dx*4.5,0)),F)
for k,q in G.items():
    if k.startswith('G2_M3'):
        x,y,z,X,Y,Z=bb(q)
        a=1 if x>0 else -1
        test(k,'collar D3.2 driver',cx(*sym(a,max(abs(x),abs(X)),max(abs(x),abs(X))+100),(y+Y)/2,(z+Z)/2,1.6),D)
P=U['L_crown_plate']
x,y,z,X,Y,Z=bb(P)
test('L_crown_plate','bare crown axial envelope',box(x,X,y,Y,z,Z+150),F|{j:q for j,q in L.items()if not j.startswith('crown')})
save('G41-sequence',o)
print('sequence rows',len(o))
q=cq.importers.importStep('G41-delta.step').val().Solids()
names=Path('G41-delta.txt').read_text().splitlines()
save('G41-exchange',[dict(id=k,valid=v.isValid(),native_mm3=vol(D[k]),step_mm3=vol(v),bounds_diff=max(abs(a-b)for a,b in zip(bb(D[k]),bb(v))))for k,v in zip(names,q,strict=True)])
print('exchange',len(q),all(v.isValid()for v in q))
