# SPDX-License-Identifier: MIT
"""Independent envelope replay against the dressed S45 body. No selection and no connection."""
from common import *
from kit import b
import tempfile
d=load((out/'joint.zip').read_bytes())
a=S();meta={row['id']:row for row in read(a.read(r+'added.csv'))}
e=frozen('EE45.zip','535e6a62d65419dc3532c05a359675b60748874f2689ae38bfd697bd54362073')
path='hardware/electrical/ee45/results/joint/'
data=read(e.read(path+'new-parts.csv'))
with tempfile.TemporaryDirectory()as t:
    f=Path(t)/'service.step';f.write_bytes(e.read(path+'service.step'))
    y=cq.importers.importStep(str(f)).val().Solids()
assert len(y)==len(data)==16
new={}
for row,v in zip(data,y):
    assert max(abs(xx-yy)for xx,yy in zip(bbox(v),map(float,row['size'].split())))<.001 and v.isValid()
    new['EE45_'+row['item']]=v
def lot(k):return meta.get(k,{}).get('lot','')
rest={k:q for k,q in d.items() if lot(k)not in ('cover','keeper','protected volume','cassette')}
keep={k:q for k,q in d.items()if lot(k)in ('cover','keeper')}
move={k:q for k,q in d.items()if lot(k)=='cassette'and k not in ('B60_volume','side_liner_-1','side_liner_1')}|new
assert len(move)==38 and len(rest)==2017 and len(keep)==20
rows=[];pairs=[]
def test(label,A,F):
    h=0;n=0;B={k:bbox(v)for k,v in F.items()}
    for k,q in A.items():
        a=bbox(q)
        for j,v in F.items():
            if j==k or not near(a,B[j]):continue
            n+=1;u=common(q,v)
            h+=int(u>.0001);pairs.append([label,k,j,round(u,6)])
    rows.append([label,len(A),len(F),n,h])
    print(rows[-1],flush=True)
test('seated with covers',new,rest|move|keep)
sweep={}
for k,v in move.items():
    x,y,z,X,Y,Z=bbox(v)
    if k.startswith('cheek'):
        f,=[f for f in v.Faces()if abs(bbox(f)[0]-X)<1e-5 and abs(bbox(f)[3]-X)<1e-5]
        assert abs(f.Area()*(X-x)-v.Volume())<.01
        sweep[k]=cq.Solid.extrudeLinear(f.outerWire(),f.innerWires(),(500+X-x,0,0)).translate((x-X,0,0))
    else:sweep[k]=b(x,y,z,500+X,Y,Z)
test('EE45 +500 service after 20 removals',sweep,rest)
for angle in (.32,.35,.65):
    test('tilt edge at +30 / %.2f'%angle,{k:v.rotate((0,-76,241),(1,-76,241),angle).translate((30,0,0))for k,v in move.items()},rest)
for x in [1,12,40]:
    test('lower stop tie loss +%d'%x,{k:v.translate((x,0,0))for k,v in new.items()if '277' in k},{k:v for k,v in (rest|move).items()if '277'not in k})
# Keep the D24 exclusion. Blank volume for EE46 central service. No allowance for leads, rails and stops.
test('EE46 preliminary exit prism',{'exit':b(-100,-89,248,700,89,335)},rest)
ids={i['source_id']for i in read(Path('load/cad-map.csv').read_bytes())if i['pack']=='B60' and i['group']in ('W45','02-carriers')}
base={k:v for k,v in rest.items()if k not in ids}
assert len(ids)==140,len(ids)
g={f'X{x} Y{s}':b(x-24,min(s*45,s*150),120,x+24,max(s*45,s*150),153)for x in (-174,158)for s in (-1,1)}
test('G45 inward loom provisional',g,base)
wr('handoff','challenge moving stationary close positive',rows)
wr('handoff-pairs','challenge id other mm3',pairs)

