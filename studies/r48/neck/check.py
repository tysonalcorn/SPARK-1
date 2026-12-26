"""R48 independent L22 challenge. Run from review root. Requires CadQuery 2.7.0."""
import csv, hashlib, io, math, zipfile
from pathlib import Path
import cadquery as cq

def read_input(name,digest):
    blob=Path('inputs','SPARK-1-'+name+'-review.zip').read_bytes()
    assert hashlib.sha256(blob).hexdigest()==digest
    return zipfile.ZipFile(io.BytesIO(blob))

z=read_input("L22","9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb")
ee=read_input("EE44","96e95b665e89e71b0fbdd637da76c03a51a22950ce49ada5db1825ebdaf15fd1")
base='hardware/electrical/ee44/results/'
assert ee.read(base+'yaw-hold.csv')==z.read('ee44-yaw.csv')
def rows(name,src=z):
    return list(csv.DictReader(io.StringIO(src.read(name+'.csv').decode())))
def check(r,**tests):
    for k,v in tests.items():
        assert math.isclose(float(r[k]),v,abs_tol=1e-7), (k,r[k],v)
    assert float(r['release'])==0

g=9.80665
bear={'CRBS808VUU':(88,15500),'CRBS808AUU':(88,9590),'CRBHV6013AUUC1':(75,24300),'CRBF3515ATUU':(65,20900)}
assert len(rows('bearing'))==48
for r in rows('bearing'):
    m,h,a=map(float,(r['kg'],r['z_cg'],r['axial_g']))
    pitch,C0=bear[r['part']]
    Fx=m*g*4.5
    Fz=m*g*a
    # Offset [0.05,0.05], transverse signs giving maximal overturning vs maximal yaw separately
    M=math.hypot(*([Fx*(h-968.2)/1000+.05*Fz]*2))
    E=math.hypot(Fx,Fx)+2000*M/pitch
    assert Fz/E<1.5
    P0=E+.44*Fz
    fs=C0/P0/3
    check(r,M_Nm=M,yaw_Nm=.1*Fx,P0=P0,P=E+.45*Fz,fs=fs,kg_at_fs3=m*fs/3)
    if r['part']=='CRBS808VUU' and a==5.5:
        print(f'VUU {m} kg Z{h}, fs {fs:.4f}, mass at screen {fs*m/3:.4f} kg, M {M:.3f}, independent yaw {Fx*.1:.3f} Nm')
assert len(rows('thermal'))==12
for r in rows('thermal'):
    T=float(r['T'])
    K=float(r['Kt'])
    R=.55*(1+.00393*(T-25))*float(r['R_scale'])
    I=1.65/K
    check(r,Rll=R,Arms=I,winding_W=1.5*I*I*R,Wh_if_20pct_3h=.9*I*I*R)
    if T==155 and float(r['R_scale'])==1.1 and K<.25:
        print(f'155C adverse {I:.4f} Arms, winding {1.5*I*I*R:.3f} W')
ids={r['id'] for r in rows('L21-mass') if r['group'] in ('upper','spinning crown')}
moving={r['id'] for r in rows('mass') if r['scope']=='vehicle rotating' or r['id'] in ids or r['id'].startswith('split')}
q=[r for r in rows('centres') if r['id'] in moving]
assert len(q)==len(moving)==610
e=math.hypot(*(sum(float(r['g'])*float(r[b]) for r in q)*1e-6 for b in 'xy'))
J=sum(float(r['g'])*(float(r['x'])**2+float(r['y'])**2) for r in q)*1e-9
print(f'Moving mass first moment {e:.8f} kg m, point inertia floor {J:.7f} kg m²')
print(f'6 rpm 100 ms pure coast at R204 {204*math.pi/50:.3f} mm arc, inertia-only energy floor {0.5*J*(math.pi/5)**2:.6f} J')
cases={'model':e,'future_38kg70mm':3.8*.070711,'target_38kg10mm':.038}
assert len(rows('balance-yaw'))==144
for r in rows('balance-yaw'):
    load=cases[r['mode']]*(g*math.sin(math.radians(float(r['grade_deg'])))+float(r['lateral_m_s2']))
    torque=load+float(r['extra_Nm'])
    A=torque/.269
    check(r,load_Nm=load,torque_Nm=torque,A=A,drive_W=1.5*.67969*A*A/.87,below_energy_intersection=int(A<2.3270961))
phase=rows(base+'whole',ee)
duration=float(next(r['minutes'] for r in phase if r['case']=='guarded' and r['path']=='target'))/60
ref={int(r['index']):r for r in rows('ee44-yaw') if r['case']=='scan_and_interaction' and r['source']=='cpu' and float(r['stationary_Arms'])==0}
yaw_s=float(ref[1]['yaw_s'])
margin=float(ref[1]['N40_margin'])
acc=g*math.sin(math.radians(10))+.5
for k,kt,R,eta in [(1,.269,.67969,.87),(2,.2421,.67969*1.1,.85),(3,.2421,.830995*1.1,.85)]:
    r=ref[k]
    a=float(r['energy_limit_stationary_A'])
    torque=a*kt
    maxe=(torque-.15)/acc
    print(f'EE44 index {k} zero-hold margin {r["N40_margin"]} Wh, model threshold {torque:.5f} Nm, offset at 3.8kg {maxe/.0038:.3f} mm (negative means infeasible)')
    for key,moment in cases.items():
        A=(moment*acc+.15)/kt
        wh=1.5*R*A*A*(duration-yaw_s/3600)/eta/.88
        print(f'  {key} {A:.4f} Arms, stationary-only cost floor {wh:.3f} Wh, best remaining {float(r["N40_margin"])-wh:+.3f} Wh')
# Probe actual BREP material at stepped bore and spool along a screw-free meridian.
parts=dict(zip(z.read('vehicle-parts.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('vehicle-parts.brep'))).Solids(),strict=True))
def radius(part,height,lo,hi,inside):
    def contains(x):
        return parts[part].isInside((x,0,height))
    assert contains(lo)==inside and contains(hi)!=inside
    for _ in range(18):
        mid=(lo+hi)/2
        if contains(mid)==inside:lo=mid
        else:hi=mid
    return round((lo+hi)/2,3)
shaft=radius('rotor',950,21,26,True)
main=radius('housing',950.99,44,49,False)
lip=radius('housing',951.01,44,49,False)
assert (shaft,main,lip)==(23.44,47.08,45.5)
print(f'BREP spool radius {shaft}, main bore {main}, lip {lip} mm')
sizes={60:(68,29,18.35,1.4,.26,42.6,4.7),70:(78,29,20.9,2.7,.43,53.4,5.9),80:(88,33,20.9,4,.52,60.6,6.7),90:(98,40,21.9,6,.67,71.6,8),100:(108,47,22.4,9,.81,83.4,9.3)}
mass=sum(float(r['grams']) for r in rows('mass') if r['scope'] not in ('bench','workholding'))/1000
slack=float(rows('trade')[0]['kg'])-mass-3.5
assert len(rows('brake'))==15
for r in rows('brake'):
    size,n=int(r['size']),int(r['extra_release_cycles'])
    H,d,L,T,m,p,w=sizes[size]
    coil=(yaw_s*w+n*.25*(p-w))/3600
    check(r,nominal_Nm=T,at_100_Nm=.8*T,at_120_Nm=.7*T,kg=m,spool_radial=d/2-shaft,case_radial=main-H/2,mechanical_axial=23.01-L,coil_Wh=coil,budget_left_Wh=margin-coil/.8)
    assert L>951-936.19 and (d/2<shaft or H/2>main)
    if n==120:
        print(f'Size {size} spool {d/2-shaft:+.2f}, main {main-H/2:+.2f}, lip {lip-H/2:+.2f} mm envelope, exceeds mass by {(m-slack)*1e3:.2f} g, adverse85C best {float(ref[2]["N40_margin"])-coil/.8:+.2f} Wh')
print('48 bearing, 12 thermal, 144 dwell, 15 brake rows reproduced. All release flags held.')

