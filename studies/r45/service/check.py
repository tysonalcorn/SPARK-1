"""EE41 inert service challenge. From R45 run python3 -B service/check.py with cadquery 2.7."""
import cadquery as cq
import io,csv,hashlib
from pathlib import Path
from zipfile import ZipFile
cq.Shape._bool_op.__defaults__=(False,)
def read(path,digest):
    b=(Path("inputs")/path).read_bytes()
    assert hashlib.sha256(b).hexdigest()==digest
    return b
def archive(b):
    return ZipFile(io.BytesIO(b))
E=archive(read("EE41-candidate.zip","3e407c2a73d9e660bb6a7550ecae8698f26fd1b0e7f50395e1c0fa231f312c1c"))
S=archive(read("SPARK-1-S41-review.zip","39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91"))
def cad(rows,brep,index="id"):
    ids=[t[index] for t in csv.DictReader(io.StringIO(rows.decode()))]
    parts=cq.Shape.importBrep(io.BytesIO(brep)).Solids()
    return dict(zip(ids,parts,strict=True))
base='studies/s41/results/tower'
T=cad(S.read(base+'.csv'),archive(S.read(base+'.zip')).read('assembly.brep'))
G=cad(read('peers/Cradle.csv','9a65e212fd09bdefeb3967a533113ec61de9e4452c7c60a22633ad35911aa1cd'),
      archive(read('peers/Cradle.zip','4002ec7b09bd00bfc012a7f04bbad13ea0e1030a37e2f8fd4da5076ade97e687')).read('assembly.brep'))
assert T.keys() & G.keys()=={'T_interface'}
A=T|G
print('S41, G41, union with G41 table:',len(T),len(G),len(A))
def electrical(name):
    prefix='hardware/electrical/ee41/fit/'+name
    return cad(E.read(prefix+'.csv'),E.read(prefix+'.brep'),'part')
P=electrical('station')
J=electrical('tools')
def bounds(s):
    q=s.BoundingBox()
    return q.xmin,q.ymin,q.zmin,q.xmax,q.ymax,q.zmax
def box(x,y,z,X,Y,Z):
    return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def overlap(v,w):
    return sum(abs(t.Volume()) for t in v.intersect(w).Solids())>1e-5
def hits(s,parts):
    a=bounds(s)
    out=[]
    for k,v in parts.items():
        b=B[k] if k in B else bounds(v)
        if all(a[i]<b[i+3] and a[i+3]>b[i] for i in range(3)) and overlap(s,v):
            out.append(k)
    return out
B={k:bounds(v) for k,v in A.items()}
for k in ('positive','negative'):
    print(k,'nominal complete 4.2 mm route conflicts',hits(P[k],A))
    P[k]=P[k].intersect(box(-50,50,244,100,170,310))
for k in ('tail23','tail33'):
    P[k]=P[k].intersect(box(0,0,378,60,120,398))
print('Seated inert station against structure, collisions:',[(k,z) for k,t in P.items() if (z:=hits(t,A))])
# End-swept partitions based on head/shaft, wall/ear. AABB unions only test hard access.
pieces=[]
for name,v in P.items():
    if name.startswith('nut'):
        continue
    if name=='cradle':
        pieces += [(name,v.intersect(box(x,75,290,X,140,400))) for x,X in ((5,46),(46,75))]
    elif name.startswith('seat'):
        pieces += [(name,v.intersect(box(50,y,300,70,Y,400))) for y,Y in ((109,112.2),(112.2,125))]
    else:
        pieces.append((name,v))
assert len(pieces)==15
for shift in (105,50):
    blocked=[]
    for k,v in pieces:
        x,y,z,X,Y,Z=bounds(v)
        for phase,c in [('X',box(x-440,y-shift,z,X,Y-shift,Z)),('Y',box(x,y-shift,z,X,Y,Z))]:
            obs=hits(c,A)
            if obs: blocked.append((k,phase,obs))
    print('Entry at Y offset',-shift,'mm, sweeps blocked',len(blocked),'/30:',blocked)
for z in (338,368):
    for y in (-10,-310):
        driver=cq.Solid.makeCylinder(5,110-y,(62,y,z),(0,1,0))
        print('Driver',z,'mm from Y',y,'hits',hits(driver,A|P))
print('Lift, press, keeper allowances vs structure and wall',
      {k:hits(J[k],A|{'wall':P['cradle']}) for k in ('lift_allowance','press_allowance','pin_bound26','pin_bound29')})
keepers={k:v for k,v in J.items() if k in ('pin26','pin29')}
for z in (0,24,33,40):
    v=P['plug'].translate((0,0,z))
    print('Lift',z,'mm, nominal pin collisions',hits(v,keepers),'upper/lower gap mm',*[round(v.distance(keepers[k]),4) for k in ('pin29','pin26')])
# Adverse drift with both pins present: enclosure of parked plug plus pointers moving toward open side.
moving=('plug','tail23','tail33')
still=A|{k:v for k,v in P.items() if k not in moving}|keepers
print('Parked blank at -26 mm Y hits',hits(P['plug'].translate((0,-26,33)),still),'so transverse escape is not established.')
# Bare straight guides with no end keepers. Extend each pin along axis through positive Y.
for key,p in keepers.items():
    x,y,z,X,Y,Z=bounds(p)
    axis=cq.Solid.makeCylinder(2,Y-y+40,((X+x)/2,y,(Z+z)/2),(0,1,0))
    env={n:v for n,v in still.items() if n!=key}|{'parked':P['plug'].translate((0,0,33))}
    print(key,'+40 mm axial removal sweep hits',hits(axis,env))
withdrawn={k:v.translate((0,40,0)) if k in keepers else v for k,v in still.items()}
print('After axial loss of both keepers, clearance of 33 mm vertical return envelope:',hits(box(15.5,87.75,338,40.5,111.75,431),withdrawn),'(socket contact at endpoint).')
path=cq.Solid.makeCylinder(2,76,(-30,99.5,318),(1,0,0))
print('Socket cross index straight -40 mm withdrawal sweep hits',hits(path,{k:v for k,v in still.items() if k!='datum'}))
print('Digital veto. Fit does not establish capture, latch actuation, usable access, reaction capacity or authorization.')

