"""Run python3 -B neck/check.py from the R46 root. Digital engineering study only."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO, StringIO
from collections import defaultdict
from decimal import Decimal
from math import hypot,sqrt
from hashlib import sha256
import csv
import cadquery as cq

def read(name,h):
    b=(Path('inputs')/('SPARK-1-'+name+'.zip')).read_bytes()
    assert sha256(b).hexdigest()==h
    return ZipFile(BytesIO(b))
L=read('L20-review','0de991e3a5cac46e53a57416b94554a4f6b4e0521c21e22ebd2f90ce52ba5878')
G=read('G42-frozen','1e492d9f4a2bb7ecded0f22fd6a6378bd213953f1cfb4bf8844682251a66c789')
def rows(k,z=L):return list(csv.DictReader(StringIO(z.read(k+'.csv').decode())))
def assembly(n):
    with ZipFile(BytesIO(L.read(n+'.zip'))) as z:
        ids=z.read('order.txt').decode().splitlines()
        solids=cq.Shape.importBrep(BytesIO(z.read('assembly.brep'))).Solids()
        assert len(set(ids))==len(ids)==len(solids)
        return dict(zip(ids,solids))
def vol(a,b):return sum(abs(s.Volume()) for s in a.intersect(b).Solids())
def cylinder(r,x,y,z,Z):return cq.Solid.makeCylinder(r,Z-z,(x,y,z))

# Independent supplier equation with component static rating in N.
f=5.5*4.5*9.80665
arm=1086.5-913.6
p=87.5
m=f*sqrt(2)*(arm+50)
static=f*(sqrt(2)+.44)+2*m/p
ratio=27700/(3*static)
reg=[r for r in rows('selection') if r['bearing']=='CRBF5515ATUU' and float(r['z'])==913.6 and float(r['fw'])==3]
assert len(reg)==4 and abs(ratio-min(float(i['fs'])for i in reg))<.00001
print('L20 digital only. CRBF5515ATUU at race center Z913.6 mm')
print(f'P0r {static:.3f} N, fs {ratio:.5f}, f3 sensitivity {5.5*ratio/3:.4f} kg, independent maximum bending {m*.001:.3f} Nm and yaw {f*.1:.3f} Nm')
print(f'Motor 12.4 Nm peak deficit {f*.1-12.4:.3f} Nm if required to restrain adverse yaw, cold winding arithmetic {3*3.46*(1.65/1.92)**2:.3f} W')
T=assembly('table')
D=assembly('dock')
mass=rows('all-mass')
assert len(T)==753 and len(D)==609 and {v['id']for v in mass}==set(T)
assert all(abs(float(r['zmin'])-T[r['id']].BoundingBox().zmin)<.01 and abs(float(r['zmax'])-T[r['id']].BoundingBox().zmax)<.01 for r in mass)
by=defaultdict(float)
for r in mass:by[r['role']]+=float(r['g'])/1000
upper=by['upper']+by['spinning crown']
rot=upper+by['spinning hub']+by['spinning lid']+.269
neck=sum(v for k,v in by.items() if not k.startswith('bench'))
bench=sum(v for k,v in by.items() if k.startswith('bench') and k!='bench boundary')
print(f'Upper incl crown {upper:.6f} kg, rotating subset incl 269g rotor {rot:.6f} kg before race and harness. Full head {neck:.6f} kg.')
print(f'Exclude bench hardware {bench:.6f} kg, boundary {by["bench boundary"]:.6f} kg.')
b=rows('studies/g42/results/budget',G)
row=next(r for r in b if list(r.values())[:2]==['110','70'] and '16.6' in r.values() and '5.5' in r.values())
remaining=110-70-float(list(row.values())[2])-16.6-neck
assert abs(remaining-(14.5266417+5.5-neck))<1e-7
print(f'G42 upper mass comparison after replacing 5.5 kg head allowance, remainder {remaining:.6f} kg.')
cost=defaultdict(Decimal); unknown=defaultdict(int)
for r in rows('delta'):
    if r['USD']=='TBD':unknown[r['scope']]+=1;continue
    val=Decimal(r['USD'])*Decimal(r['order_qty'])
    assert abs(val-Decimal(r['subtotal_USD']))<Decimal('.0051')
    cost[r['scope']]+=Decimal(r['subtotal_USD'])
for scope in ('neck','guard','shared','gauge','dock'):
    print(f'{scope} historical priced subtotal USD {cost[scope]:.2f}, unknown lines {unknown[scope]}')
print('future unknown lines',unknown['future'])
print('Table race block dimensions',tuple(round(a,3)for a in [T['CRBF5515ATUU'].BoundingBox().xlen,T['CRBF5515ATUU'].BoundingBox().zlen]))
for name,radius in [('inner_M5_',32.5),('outer_M5_',52.5)]:
    q=[a for n,a in T.items() if n.startswith(name)]
    assert len(q)==8 and all(abs(hypot(a.BoundingBox().center.x,a.BoundingBox().center.y)-radius)<1e-5 for a in q)
    print(name,len(q),'pitch circle',radius*2,'mm')
# Dock checks without importing any original generator code.
A,P,K,R,Y=[D[k]for k in ('tool_063_A','adapter_disc','master_063_K','support_boundary','clock_dowel')]
disc=P.Volume()*2.7e-6
dock=disc+upper+.27+.06
print(f'Dock disc {disc:.6f} kg. Detached load {dock:.6f} kg. Replaces drive stack.')
for kg in (dock,5.5):
    # Hypothetical moments at interface. No permitted combined load assumed.
    axial=kg*4.5*9.80665
    mxy=axial*sqrt(2)*(1086.5-918.2+50)*.001
    print(f'Dock comparison {kg:.4f} kg under 4.5g XYZ yields {mxy:.3f} Nm in the adverse orientation before external tool force.')
for d in (0,.01,.02,.03):
    test=P.translate((d,0,0))
    a,y=vol(test,A),vol(test,Y)
    print(f'Disc +X {d:.3f} mm, tool interface overlap {a:.6f} mm3, fixed clock pin overlap {y:.6f} mm3')
    assert (a>1e-5)==(d>.0225) and (y>1e-5)==(d>0)
for stem,early,late in [('tool_axis_',A,K),('master_axis_',K,A)]:
    for i in range(4):
        w=D[stem+str(i)].BoundingBox()
        lo,hi=(820,w.zmin) if stem.startswith('tool') else (w.zmax,1080)
        gauge=cylinder(4.5,w.center.x,w.center.y,lo,hi)
        assert vol(gauge,early)<1e-5 and vol(gauge,late)>1e-5
    print(stem,'four driver shanks clear near-side block before coupling, four obstructed by opposite block afterwards')
exit_gauge=cylinder(15,0,0,805,829)
for a,k in [(T,'site_boundary'),(assembly('tall-rejected'),'Ytie')]:
    v=vol(exit_gauge,a[k])
    assert v>100
    print(f'Rotary lower exit vs {k}: {v:.3f} mm3 overlap')

