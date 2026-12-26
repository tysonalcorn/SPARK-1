# SPDX-License-Identifier: MIT
"""Offline digital review. Python 3.11+, CadQuery 2.7.0. Run python wheel.py > wheel.txt"""
from pathlib import Path
import hashlib, csv, io, zipfile, itertools, math
import cadquery as cq
src=Path(__file__).resolve().parents[1]/'inputs'/'SPARK-1-G45-frozen.zip'
digest=hashlib.sha256(src.read_bytes()).hexdigest()
assert digest=='da3f706ebae9e1cf98c349aaa32c97afa5fd4eb3ab9d8dd4dc1f4633a0428136'
print('Study only. G45 SHA256',digest)
z=zipfile.ZipFile(src)
def raw(s): return z.read('studies/g45/results/'+s)
def rows(s): return list(csv.DictReader(io.StringIO(raw(s+'.csv').decode())))
def shapes(s):
    return dict(zip((r['id'] for r in rows(s)),cq.Shape.importBrep(io.BytesIO(raw(s+'.brep'))).Solids(),strict=True))
from functools import cache
@cache
def box(t):
    b=t.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def inspect(a,b):
    def bounds(d): return {k:box(t) for k,t in d.items()}
    A,B=bounds(a),bounds(b)
    checked=set()
    hit={}
    for i,j in itertools.product(A,B):
        if i==j or (j,i) in checked: continue
        if any(min(A[i][k+3],B[j][k+3])-max(A[i][k],B[j][k])<1e-5 for k in range(3)):continue
        checked.add((i,j))
        vol=sum(abs(t.Volume()) for t in a[i].intersect(b[j]).Solids())
        if vol>1e-4: hit[i+'/'+j]=round(vol,4)
    return len(checked),hit
v=shapes('overview')
access=shapes('access')
d={r['id']:v[r['id']] for r in rows('overview') if r['group']=='drive'}
p=shapes('pod')
assert len(v)==1985 and d.keys()==p.keys() and len(access)==32
assert max(abs(s.Volume()-d[k].Volume()) for k,s in p.items())<1e-3
assert max(abs(a-b) for k in d for a,b in zip(box(d[k]),box(p[k])))<1e-5
print('overview / installed drive / access tools',len(v),len(d),len(access))
w=[t.Center().toTuple() for k,t in d.items() if k.endswith('_tread')]
print('contact xy, axle z mm',[[round(f,3) for f in q] for q in w])
print('new drive x complete body plus internal checks, mm3',inspect(d,v))
print('access gauges excluding leads x complete body, mm3',inspect(access,{k:s for k,s in v.items() if not k.endswith('_plug')}))
print('rear plate to rear-L tab mm',round(d['Laft_plate'].distance(v['T8_L0_rear_L']),6))
print('mate to fitted neighbor / second mate / plate / rail mm',
      [round(access['Lfore_0_mate'].distance(t),6) for t in
       [d['Lfore_1_plug'],access['Lfore_1_mate'],d['Lfore_plate'],d['L_rail']]])
# Actual lead gauges translated as rigid bodies. These are discrete poses only.
plugs={k:s for k,s in d.items() if k.endswith('_plug')}
for delta in (25,26.1):
    test={k:s.translate((0,delta*(-1 if k[0]=='L' else 1),0)) for k,s in plugs.items()}
    print('all leads drawn inward mm',delta,'x rest',inspect(test,{k:s for k,s in v.items() if k not in plugs}),'internal',inspect(test,test))
for x in (14,26):
    pack=cq.Solid.makeBox(282,186,99,(x-141,-93,36))
    print('N20 reservation x',x,'intersections mm3',inspect({'N20':pack},v),'front plug gap mm',round(pack.distance(d['Lfore_0_plug']),6))
body=d['Laft_body']
t=body.translate((0,0,-2)).rotate((0,236,0),(1,236,0),1)
print('case bottom mm flat / 2 mm down +1 deg local roll / margin at 6.35',*[round(q,5) for q in [box(body)[2],box(t)[2],box(t)[2]-6.35]])
a=math.radians(1)
print('settling to contact at 1 deg mm', round(10-((236-125.2)*math.sin(a)+6.35)/math.cos(a),5))
print('outer toe geometric limit mm',round(min(box(d['Laft_plate'])[4],box(d['L_rail'])[4])-118,4))
# Report the conditional arithmetic separately. The balance row is an input, not a measured CG.
park=next(r for r in rows('balance') if r['pose']=='park' and float(r['wheel'])==5 and float(r['bay'])==20)
m,x,y,h=[float(park[k]) for k in ['total','X','Y','Z']]
g=9.80665
wgt=m*g
front=(x+202)/378
right=(236-y)/472
r=.0675
lip=.00635
moment=math.sqrt(lip*(2*r-lip))
tau=lambda frac: 1.5*wgt*(frac*moment+.055*r/4)
max_frac=(23.6/(1.5*wgt)-.055*r/4)/moment
# Nonnegative force reactions, fixed front/rear and side totals. No fourth constraint assumed.
lo,hi=max(front+right-1,0),min(front,right)
print(f'Front-right share feasible [{lo:.6f},{hi:.6f}], nominal bilinear {front*right:.6f}, threshold at 23.6 Nm {max_frac:.6f}')
print('6.35 mm torque Nm, bilinear x1.5 share / upper bound / 53% witness',*[round(tau(q),5) for q in [1.5*front*right,hi,.53]])
print('53% witness wheel reactions N FR FL RR RL',*[round(fr*wgt,4) for fr in [.53,front-.53,right-.53,1-front-right+.53]])
print('static FR, FL support loss misses mm',*[round(2*q/math.hypot(1/189,1/236),5) for q in (lo,front-right)])
print('full friction static margin mm mu=.6 + .01 grade',round(176-x-.61*h,4))
print('turn drag / total limit / zero net longitudinal force limit (Nm)',*[round(f,4) for f in [.6*wgt*.189,.45*wgt*.236,.45*wgt*.236*2*(1-right)]])
print('braked wheel tire torque at quarter weight, mu 0.35 Nm',round(.35*wgt*r/4,5))
print('unopposed moment Nm single side 22.2N, 1% grade',round((22.2+.01*wgt)*.236+22.2*.263-.01*wgt*y/1000,5))
k=.18; arm=.236-y/1000; speed=.06; a=.35*g*(1-right)
t_stop=speed/a
t_patch=t_stop/(1+(arm/k)**2)
print('constant saturated force sensitivity: center stop ms, inferred yaw deg/s, first braked rail zero longitudinal speed ms, yaw then deg/s',*[round(f,4) for f in [1e3*t_stop,math.degrees(speed*arm/k**2),1e3*t_patch,math.degrees(a*t_patch*arm/k**2)]])
def equiv(kg,n,pre,pry,toe):
    force=kg*g*1.5/n
    return math.hypot(1000*pre+force*pry*(118/toe-1), math.sqrt(3)*.6*force)
q=[equiv(*args) for args in itertools.product([27.5,49.5,77],[1,2],[0,5],[1,1.5],[7,10])]
print('M6 reference failures of 48 at 11.6 and 19.5 kN',*[sum(f>cap for f in q) for cap in (11600,19500)])
print('49.5kg, 2 screws, 5kN preload, 1.5 prying, toe max7.2, equiv N',round(equiv(49.5,2,5,1.5,7.2),3))
t=float(next(r['hours'] for r in rows('payload') if r['scaled']=='0'))
budget=960*.75*.8
print(f'N20 4h at 82W margin Wh {budget-4*82:.2f}, {t:.4f}h limit {budget/t:.3f}W, 82W margin {budget-t*82:.2f}Wh, with 4 hypothetical 10W brakes at 55% duty 90% efficiency other allowance {budget/t-40*.55/.9:.3f}W')
print(f'4 x 23.6Nm at 60mm/s ideal shaft sum {4*23.6*.06/r:.3f}W. Electrical input and brake release current unknown.')
