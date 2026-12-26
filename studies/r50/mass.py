"""Independent signed mass and pack budget comparison. Standard library only."""
import math,zipfile,csv
from decimal import Decimal
from pathlib import Path
s=Path('../S46/studies/s46')
def tab(p):
    with open(p,newline='')as f:return list(csv.DictReader(f))
def vector(r):
    m=float(r.get('kg',r.get('signed_kg')))
    if m==0:return [0]*4
    return [m]+[m*float(r[q])for q in 'xyz']
def plus(*rows):return [math.fsum(v) for v in zip(*rows)]
def as_cg(x):return [x[0]]+[z/x[0]for z in x[1:]]
def show(k,q):
    m,x,y,z=as_cg(q)
    print(k,'kg, xyz mm',*(round(v,6)for v in [m,x,y,z]))
    # Front-right loss, gravitational projection, flat static. No backup contact.
    an=(x+202)/378+(236-y)/472-1
    print('Front right loss outside support triangle, mm',round(an/math.hypot(1/378,1/472),4))
base=tab(s/'ledger/parked.csv')
body=tab(s/'ledger/joined-ids.csv')
with zipfile.ZipFile(s/'results/S46-full.zip')as z:
    assert [r['cad_id'] for r in body]==z.read('order.txt').decode().splitlines()
p=plus(*map(vector,base))
print('Parked by ID, balance',round(sum(float(r['kg'])for r in body),7),round(p[0]-sum(float(r['kg'])for r in body),7))
show('parked S46',p)
for label,delta_path,ref_path in [('G46 mechanical','split/check/split-delta.csv','split/check/split-summary.csv'),('S46 electrical','results/electrical-delta.csv','results/electrical-totals.csv')]:
    diff=tab(s/delta_path)
    total=plus(p,*map(vector,diff));show(label,total)
    confirm=tab(s/ref_path)[0]
    target=[float(confirm['kg' if 'kg'in confirm else 'S46D_kg'])]+[float(confirm[q])for q in 'xyz']
    print('Discrepancy to published kg, xyz',*[round(t-r,6)for t,r in zip(as_cg(total),target)])
    assert abs(total[0]-target[0])<1e-5
tot={r['label']:vector(r)for r in tab('../L25/totals.csv')}
for test in ['panel','trial + mount reserve']:
    adjust=plus(tot['S46 adjusted L25 '+test],[-v for v in tot['S46 adjusted existing']])
    show('S46 electrical + L25 '+test+' sensitivity',plus(total,adjust))
price=Decimal(0)
lines=tab(s/'results/D-comparison.csv')
priced=[r for r in lines if r['price_basis']!='TBD']
for r in priced:
    ext=Decimal(r['qty'])*Decimal(r['price_basis'])
    assert ext==Decimal(r['reference_usd']) and r['release']=='0'
    price+=ext
print('Comparison only, price USD, priced subset, unknown',price,len(priced),len(lines)-len(priced))
print('Geometric series only, four 9 Ah units at 12.8 V',4*9*12.8,'Wh, dispatch',4*9*12.8*.75*.8,'Wh before sag')
# Deflection at the saddle is conditional on the mount, not a restraint claim.
force=4.6*1.5*3*9.80665
length=217.5-128
I=12*11**3/12
print('One-post 3 g proxy, N, moment Nm, MPa, mm',*(round(v,6)for v in (force,force*length/1000,force*length*5.5/I,force*length**3/(3*69000*I))))

