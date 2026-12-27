# SPDX-License-Identifier: MIT
"""Offline L42 checks. Supply the directory of original input CSVs."""
from pathlib import Path
import csv
from hashlib import sha256
import math
import sys


def rows(name):
    path=Path(sys.argv[1])/(name+'.csv')
    if name in ('G62mass','S60mass') and len(sys.argv)==4:
        path=Path(sys.argv[2 if name=='G62mass' else 3])/'mass.csv'
    if name in {'paired39','coil41','space42','G62mass','S60mass','BOM41','shop41'} and not path.is_file():
        return []
    if name in pins and sha256(path.read_bytes()).hexdigest()!=pins[name]:
        raise ValueError("Different source "+name)
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(a,b,eps=1e-6):
    if abs(a-float(b)) > eps:
        raise ValueError((a,b))


# Frozen values permit a compact replay with no duplicate historical CSVs.
pins={
 'parts42':'9a9a5ba4b8e9856230f16172a90278557571dbc48d80dcaf2d6cbf70f2e68f60',
 'tools42':'889885642aa7e024a559795f6c876edd93a589bb0f409e3fbffe3b3f168de5a6',
 'press42':'c56e020d65be4f9abafae6bfcf7e108b107b584425081093969c680a0925f45a',
 'space42':'1948cadccdd716311eab540f89a482caa35d0b83da9613da970a427ec6a2f2c9',
 'BOM41':'d0249f107139fb555caaa3c82f2be0a732f077bca368093903c67ad77ab77bec',
 'shop41':'f1e723f5cc4396771b136aa2dc06e135d8976905e4ff13fe1c4295f0618eca0b',
 'G62mass':'8b19f1c97a0826df56845cdd825dd8eebc4a51005432b5ae3a5e17a19626a847',
 'S60mass':'3920ba9b987881456479179787e4715be44a633e40e3a22bfc8d76b76859d9c7',
 'paired39':'ee07182e3078c8390bd515891110d4d31034b4672a535418d8396d5f7930d2b0',
 'coil41':'94364f458e76d77172b30f9d3499d23ff36b697edf75d30c19b0d9191fc4c163'}
print('R65 L42 | digital study, no build or motion release')
# Both bases use the earlier K39 allocation. Account for the paired support once.
base={r['bundle']:float(r['kg']) for r in rows('G62mass') if r['pose']=='park'}
s60={r['architecture']:float(r['kg']) for r in rows('S60mass') if r['case']=='park'}
base=base or dict(L41=127.90126749,tangent=127.45068723)
s60=s60 or dict(core=116.51131644315969,option=131.84755057924963)
d41=base['L41']-base['tangent']
parts=rows('parts42')
d42=sum(float(r['kg'])*(1 if r['scope']=='add' else -1) for r in parts)
print(f"L41 support {d41:+.6f} kg, L42 tie change {d42:+.6f} kg, total {d41+d42:+.6f} kg")
for name,value in [('G62',base['tangent']),('U60',s60['core']),('B60',s60['option'])]:
    print(f"{name} parked plus support {value+d41+d42:.3f} kg before powered completion")
# Rounded 16 x 36 section, two through holes. The long trial is 0.1 mm oversize.
area=16*36-(4-math.pi)*2.3**2-2*math.pi*3.4**2
for r in rows('press42'):
    check(area*max(0,float(r['trial'])-108),r['overlap'])
k=69000*area/108
print(f"Section {area:.2f} mm2. Rigid end restraint at +0.10 mm: {k*.1/1000:.2f} kN per member")
# Upper stiffness screen for one castellated-nut position on a 1 mm pitch.
# Two identical steel ties, all-metal bearing span. Ignore washer/seat compression.
kb=200000*20.1/(2*75.6)
print(f"One stud, fixed grip, 1/6 turn: {kb/6000:.3f} kN. Length change at 2 kN: {2000/kb:.4f} mm")
# Reduced transfer at the stiffest end restraint. Report both signs.
# The lean replay uses signed extrema extracted from the pinned source.
space=rows('space42')
for w,loss,k,force in [(1,0,1,4547.522),(1,0,-1,7893.447),(-1,0,-1,8286.171),(-1,-1,1,10150.566)]:
    if space:
        peak,=[float(q['peak']) for q in space if q['metric']=='M5_N'
              and tuple(float(q[t]) for t in ('stiffness','web_loss','tie_loss','web_scale','tie_scale'))==(5e7,w,loss,1,k)]
        check(peak,force,.001)
    print(f"M5 proxy, web lost {w:+}, tie loss {loss:+}, tie model {k:+}: {force:.1f} N, headroom {8230-force:+.1f} N")
tools=rows('tools42')
for name in ('drop','socket_pre_pin','socket_late','stud_bench','stud_late','pin_push','pin_late'):
    seq=[r for r in tools if r['case']==name]
    print(f"G62 {name} blocked {sum(int(r['hits'])>0 for r in seq)}/{len(seq)}")

# Independent output-side constant plateau sensitivity. Zero brake before delay.
h,=([r for r in rows('paired39') if r['share']=='1.0' and r['mode']=='challenge'] or
     [dict(inertia=.03742745131044122,assist=3.1889075797793853,moment_upper_kgmm=51.079356081984024)])
def annulus(outer,inner,length):
    return math.pi*7850*length*(outer**4-inner**4)/2


J=float(h['inertia'])+12.2e-6+sum(annulus(d,.0095,L) for d,L in
    [(.0175,.0228),(.025,.007),(.013,.002)])
external=float(h['assist'])
check(external, float(h['moment_upper_kgmm'])*.001*4.5*math.sqrt(2)*9.81)


def travel(drive,cut,delay=.024,brake=5.49):
    omega=5.4*math.pi/30
    duration=delay if cut is None else min(cut,delay)
    net=brake-external-(drive if cut is None else 0)
    if net<=0:
        return math.inf
    speed=omega+(external*delay+drive*duration)/J
    angle=omega*delay+(.5*external*delay**2+drive*duration*(delay-duration/2))/J
    twist=1000*brake*22.8*32/(math.pi*(35**4-19**4)*79000)
    return .4+math.degrees(angle+J*speed**2/(2*net)+twist)


for dt in (.024,.033):
    lo,hi=0.,5.49-external
    for _ in range(48):
        mid=(lo+hi)/2
        if travel(mid,None,dt)>10:
            hi=mid
        else:
            lo=mid
    print(f"P1 {1000*dt:.0f}ms jam cut 17ms {travel(1.96133,.017,dt):.3f} deg, sustained {travel(1.96133,None,dt):.3f} deg")
    print(f"  Sustained drive ceiling for 10 deg: {lo:.3f} Nm" if lo else "  Even zero drive exceeds 10 deg")
print(f"Hot 4 Nm, jam cut at 17 ms: {travel(1.96133,.017,brake=4):.3f} deg")
motor=.54/.87+.72/.85
surge=2.16/.87+.72/.85
coils={r['id']:r for r in rows('coil41') if float(r['control'])==10}
for name,temp,V,eta in [('P1_option',0,22.15,.90),('P1_reg',0,22.70,.88),('P1_winter',-20,22.70,.88)]:
    R=48*.93*(1+.00393*(temp-20))
    watts=10+V**2/(R*eta)
    if coils:
        check(watts+motor,coils[name]['run'])
        check(watts+surge,coils[name]['surge'])
    print(f"{name}: run/overlap {watts+motor:.3f}/{watts+surge:.3f} W. 25 W max coil V {math.sqrt((15-motor)*R*eta):.3f}/{math.sqrt((15-surge)*R*eta):.3f}")

stock=rows('BOM41')
shop=rows('shop41')
if stock and shop:
    check(sum(float(r['extended']) for r in stock if r['scope']!='yaw only' and r['currency']=='USD'),449.86)
    check(sum(float(r['allowance'])+float(r['rate'])*float(r['hours']) for r in shop if r['scope']=='base' and r['case']=='planning'),3025)

for n in ['G62','B60','U60']:
    f=rows(n+'fit42')
    assert len(f)==124 and all(int(r['hits'])==0 for r in f)
    print(n,'nominal fit subjects',len(f),'with zero recorded contacts')
verified=0
for r in rows('stop42'):
    if r['share']!='1.0' or r['mode']!='challenge' or r['model'] not in ('isolated','hot','delayed','coil') or r['rpm']!='5.4':continue
    cut=float(r['cut'])*.001 if r['cut'] else None
    dt=float(r['delay'])*.001
    if cut and cut>dt:continue
    calc=travel(float(r['drive']),cut,dt,float(r['B']))
    if math.isinf(calc):assert not r['deg']
    else:check(calc,r['deg'],.0001)
    verified+=1
print('L42 exact step and lost-stop comparisons',verified)
assert verified>25
for jam in [1.96133,4.95]:
    for delay,torque in [(.024,5.49),(.033,5.49),(.024,4)]:
        def ang(t):return travel(jam,t,delay,torque)
        a=0;b=delay
        for _ in range(50):
            c=(a+b)/2
            if ang(c)>10:b=c
            else:a=c
        print('fault',jam,'delay',delay,'brake',torque,'angle at 5/10 ms',round(ang(.005),3),round(ang(.010),3),'cut deadline ms',round(a*1000,3) if ang(0)<=10 else 'fails at zero')
for r in rows('yaw42'):
    fixed=float(r['control'])+float(r['monitor'])+float(r['V'])*float(r['I'])/float(r['driver_eta'])
    den=float(r['R'])*float(r['eta'])
    power=fixed+float(r['coil_V'])**2/den
    check(power,r['simul'])
    if r['control']=='10'and r['id']in ('goal','reg','drive_fault','hot_electronics'):
        print('L42',r['id'],'combined W',round(power,4),'max coil V at 25 W',round(math.sqrt((25-fixed)*den),4))
