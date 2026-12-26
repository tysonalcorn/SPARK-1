"""L19 head supports. Standard library only. Run python3 -B head/audit.py from R45."""
from csv import DictReader
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from zipfile import ZipFile

raw=Path('inputs/SPARK-1-L19-review.zip').read_bytes()
assert sha256(raw).hexdigest()=='7b281afe966d7d966584a2f0bd09af999d00729c67052f0a3aa4a8eab754969f'
z=ZipFile(BytesIO(raw))
def rows(f):
    return list(DictReader(StringIO(z.read(f+'.csv').decode())))
def bounds(r):
    return list(map(float,r['bounds'].split()))
def center(r,i):
    b=bounds(r)
    return (b[i]+b[i+3])/2

g=9.80665
F=5.5*g
print('L19 alternate supports, digital HOLD. Assumed head action 5.5 kg at Z1055, |X|=|Y|=50 mm.')
for label,src in [('W','installed'),('C','G41-installed')]:
    r=rows(src)
    clamp=sum(float(v['grams']) for v in r if v['role'] in ('saddle','shoe','jack'))/2000
    jack=next(v for v in r if v['id']=='AMF_75788_1')
    radius=(bounds(jack)[3]-bounds(jack)[0])/2
    half=center(jack,1)
    peak=4.5*(2*F*(1+.25/.1)+clamp*g)
    print(f'{label} one saddle with jack {clamp:.5f} kg, whole static load to one side {F+clamp*g:.3f} N.')
    print(f'  Illustrative 4.5g, 0.25 mm drop, linear 0.1 mm stop plus local weight {peak:.2f} N.')
    if label=='W':
        print(f'  W only, F1 midspan vertical static reference {145*4.448221615:.2f} N. No impact rating.')
    print(f'  Light jack at y50, centerline static reaction {F*(half-50)/(2*half):.3f} N.')
    print(f'  Even crediting full jack radius {radius:.1f} mm, unresolved static X-offset moment >= {F*(50-radius)/1000:.3f} Nm.')
    # Lost rectangular corner. Opposite point force is -(Mx/y+My/x)/2 for
    # positive offset and load toward the removed corner. Each axis at 4.5g.
    for tag,h in [('yoke_M5',865),('crown_M4',980.7)]:
        group=[v for v in r if v['id'].startswith(tag)]
        x,y=(sum(abs(center(v,i)) for v in group)/len(group) for i in (0,1))
        opening=4.5*F*(1055-h+50)*(1/x+1/y)/2
        print(f'  Lost {tag} station at {x:.1f}/{y:.1f} mm, opposite station opening {opening:.2f} N.')
print('Station results are centered-group equilibrium, not individual fastener capacities. No torso inertia included.')
p={v['id']:v for v in rows('peers/Cradle')}
beam=p['upper1']
span=center(p['end1_1'],0)
print(f'C upper bar center Y{center(beam,1):.1f} versus Y{half:.1f} jack. Offset torque {abs(half-center(beam,1))*(F+clamp*g)/1000:.3f} Nm if centered local mass.')
print(f'C lost bar-end support at |X|{span:.1f} leaves {(F+clamp*g)*span/1000:.3f} Nm if centered, before bar weight.')
print(f'C retained bar volume {float(beam["volume"])/1000:.2f} cm3. At illustrative 2.70 g/cm3 bar + saddle {float(beam["volume"])*2.7e-6+clamp:.3f} kg before other hardware.')
s={v['id'] for v in rows('G41-sequence') if v['stage']=='driver before crown' and v['hits']=='0'}
late={v['id'] for v in rows('G41-fit') if v['stage']=='before shell tool' and v['other']=='crown' and int(v['hits'])}
assert s==late and len(s)==16
print('C ledger matches 16 early tool axes to 16 blocked after crown. Independent support must precede closure and persist through reversal.')
print('C and W are mutually exclusive. No full loaded bridge approach, retention or foundation is qualified.')
