# SPDX-License-Identifier: MIT
"""R51 independent digital checks. CadQuery 2.7. No hardware access."""
from pathlib import Path
import csv, math, io
import cadquery as cq
base=Path(__file__).resolve().parents[1]
g=base/'G47/studies/g47/results'
e=base/'EE48/hardware/electrical/ee48/tables'
def rows(path,name):
    return list(csv.DictReader((path/(name+'.csv')).read_text().splitlines()))
def scalar(r,k):return float(r[k])
def total(group):
    m=sum(scalar(r,'kg') for r in group)
    return [m]+[sum(scalar(r,'kg')*scalar(r,k) for r in group)/m for k in 'xyz']
def check(row,v):
    assert all(abs(x-scalar(row,k))<.0002 for x,k in zip(v,['kg',*'xyz']))
ledger=rows(g,'ledger')
check(rows(g,'mass')[0],total(ledger))
delta=rows(e,'delta_mass')
vehicle=[t for t in rows(e,'vehicle') if not float(t['hub_credit'])]
for t,s in zip(rows(g,'mass')[:5],vehicle,strict=True):
    check(s,total([t]+delta))
    assert t['pose']==s['pose']
print('Park mass and CG incl retained hub, panel allowance',total(ledger+delta))
print('New D and breakout etc kg, panel kg',total(delta)[0],delta[-1]['kg'])
# Hold the AM branch exactly at its 9 A planning ceiling. Solve remaining loads.
for R in [.15,.22]:
    v=45.
    for _ in range(40):
        v=46-.2-R*(9+(129.94871795+16.8)/.81/(v-.14)+54/.8/(v-.13)+13/v+.015)
    budget=(v-.14)*.82*9-2-75.9439833
    print('R, max arm W in this screen, difference to 240W',R,budget,budget-240)
    for eff in [.52,.40]:
        # Factored level lift as a stress test, not an expected operating point.
        shaft=32.92*19.8*math.pi/30
        print('eff proxy, electrical floor W, W left for other joints before drive loss',eff,shaft/eff,budget-shaft/eff)
geom=cq.Shape.importBrep(io.BytesIO((g/'vehicle.brep').read_bytes())).Solids()
parts=dict(zip([r['id'] for r in rows(g,'vehicle')],geom,strict=True))
assert len(parts)==len(geom)==2138
assert all('Q%d_shell'%i in parts and 'L%d_panel'%i not in parts for i in range(4))
root={i:t for i,t in parts.items() if i.startswith('G46_') and i not in ('G46_hi','G46_lo')}
assert len(root)==44 and not any(i.startswith(('G28_U_channel','G28_S_')) for i in parts)
mass={}
for k,t in root.items():
    rho=2.70 if k in ('G46_channel','G46_face','G46_cup') else 7.85
    mass[k]=1.6 if k=='G46_HJ2_90' else t.Volume()*rho*1e-6
# G46 mass90 retired rows, sign reversed. Moving subset includes 16 output bolts.
prior,prior_moving=1.89512149,.35103734
m=sum(mass.values())
mv=sum(v for k,v in mass.items() if k.startswith(('G46_output','G46_channel')))
assert abs(m-prior-float(ledger[2]['kg']))<1e-6
print('Whole root, moving portion, delta all, delta moving kg',m,mv,m-prior,mv-prior_moving)
jaws=[parts['G46_'+i] for i in ('lo','hi')]
jaw=sum(t.Volume() for t in jaws)*1.27e-6
print('Two fingers only, kg total and increase',jaw,jaw-2*.00774192)
for k in ['G28_R_web-1','G28_R_web1']:
    for i in ['G23_tie','G46_cup','Y_plate']:
        print('Boundary separation mm',k,i,parts[k].distance(parts[i]))
# Rigid parked chain clocking challenge around shoulder only. Wrist and elbow angles fixed.
# Journal axis parallel to Y, positive rotation lowers the forward jaw.
for deg in [0,.25,.5,1,2]:
    a=jaws[0].rotate((-12.6,0,930),(-12.6,1,930),deg)
    for key in ['S25_sleeve','S25_dummy','G44_USB_grip']:
        b=parts[key]
        overlap=sum(abs(s.Volume()) for s in a.intersect(b).Solids())
        print('Shoulder deg / obstruction / common mm3',deg,key,round(overlap,6))
print('Vertical separation, parked jaws to U deck mm',min(a.BoundingBox().zmin for a in jaws)-parts['U0deck'].BoundingBox().zmax)
