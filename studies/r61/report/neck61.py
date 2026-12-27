"""Optional check on C37, B36. Shape comparison and adverse cowl/seat pairs."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import io,sys,csv,cadquery as cq
p=Path(sys.argv[1])
cq.Shape._bool_op.__defaults__=(False,)
def load(name):
    b=(p/(name+'.zip')).read_bytes()
    with ZipFile(io.BytesIO(b))as z:
        s=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
    print(name,len(s),sha256(b).hexdigest())
    return s
a,b=load('B36'),load('C37')
rows=list(csv.DictReader((p/'delta37.csv').open()))
diff={k for k in a if abs(a[k].Volume()-b[k].Volume())>.01}
assert {r['id']for r in rows}==diff.union(set(b)-set(a))
print('changed and additional',len(diff),len(set(b)-set(a)))
for r in rows:assert abs(b[r['id']].Volume()-float(r['mm3']))<.0001
for k in sorted(q for q in b if q.startswith('Cowl37_')):
    v=b[k]
    s=1 if 'front' in k else -1
    seat=b[k.replace('Cowl37','T8_U2')]
    for d in (.1,5):
        def clash(dz):
            return sum(t.Volume() for t in v.translate((s*d,0,-dz)).intersect(seat).Solids())
        L,H=0,1.3
        assert clash(0)<1e-6 and clash(H)>.0001
        # Explicit contact witnesses, no monotonicity credit.
        for _ in range(10):
            m=(L+H)/2
            if clash(m)>.0001:H=m
            else:L=m
        print(k,d,'down mm clear/interfere, volume at 1.3 mm',round(L,5),round(H,5),round(clash(1.3),4))



def data(k):return list(csv.DictReader((p/k).open()))
v=data('envelope37.csv')
for row in v:
    assert abs(max(float(row['dr'])-6,float(row['dz'])-2.2)-float(row['large']))<1e-7
print('changed',len(v),min(float(row['large'])for row in v))
v=data('carry37.csv')
t=[r for r in v if float(r['large'])<=0]
print('carry',len(v),len(t),len({r['changed'] for r in t}),len({r['against']for r in t}))
for m in [.85,2]:
    rail=b['rail'].rotate((0,0,0),(0,0,1),96).translate((0,-m,0))
    print('C37 yaw 96deg Y shift',-m,'keeper 2 overlap',round(sum(t.Volume()for t in rail.intersect(b['keeper_2']).Solids()),6))

