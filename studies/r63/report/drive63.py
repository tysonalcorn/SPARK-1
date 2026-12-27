# SPDX-License-Identifier: MIT
"""Signed mass, service, bearing and steering checks. Comparison, not operational limits."""
from pathlib import Path
from math import fsum,hypot,pi,sqrt
from decimal import Decimal
import csv,sys
s,g=map(Path,sys.argv[1:])
def read(p,n):
    with (p/(n+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def moment(rr):
    return tuple(fsum(float(r[k])for r in rr) for k in ['kg','mx','my','mz'])
def verify(name,m,ref):
    assert all(abs(a-float(ref[k]))<1.e-5 for k,a in zip(['kg','mx','my','mz'],m))
    print(name, 'kg and CG mm:','%.6f'%m[0],*(round(a/m[0],4)for a in m[1:]))
M={r['case']:r for r in read(s,'mass58')}
q=read(s,'signed58')
U=[r for r in q if r['source']not in ('retire_vault','D58','D2')]
ledger=read(g,'ledger')
v=next(r for r in ledger if r['tag']=='conditional_vault')
assert abs(fsum(float(r['kg'])for r in q if r['source']=='retire_vault')-float(v['kg']))<1.e-5
lower=read(s,'lower')
for a,b in zip(moment(lower),moment([r for r in q if r['source']=='D58'])):assert abs(a-b)<1.e-5
verify('Upper',moment(U+[v]),M['upper_K39'])
d=[r for r in q if r['source'] in ('D58','D2')]
verify('Lower',moment(d),M['lower'])
verify('D2',moment(U+[v]+d),M['D2'])
verify('No vault credit',moment(U+d),M['D2_no_vault_credit'])
assert abs(moment(U+[v]+d)[0]+8.8-float(M['sizing_only']['kg']))<1.e-5
print('D2, guard and sizing increments together (same hardware not proved) kg',round(moment(U+d)[0]+8.8,4))
def limits(name,m,x,y,z,b):
    # Rigid downhill comparison. One wheel's brake open but its normal contact retained.
    grade=.02
    W=m*9.80665/hypot(1,grade)
    d=grade+.05*hypot(1,grade)
    xe=x+z*d
    loss=lambda p:((p+11)*b-y*187)/hypot(187,b)
    rear=(176-xe)/374
    right=.5-y/(2*b)
    H=W*d*right
    print(name,'RF removed: outside mm static/dynamic',round(loss(x),3),round(loss(xe),3))
    print('RF free: right rear design Nm, minimum right rear N at mu=.2, product allocation N, required mu',
          *(round(t,3)for t in (1.5*.075*H,1.5*H/.2,W*right*rear,1.5*d/rear)))
    # Same-location emergency wheel, unbraked. Never count a steel shoe as this contact.
    a=max(0,W*(right-rear))
    bmax=min(W*(1-rear),W*right-1.5*H/.2)
    print('Ideal backup RF reaction band at mu=.2, N',round(a,2),round(bmax,2),'remaining width',round(bmax-a,2))
    print('Aft-only feasibility needs mu >=',round(1.5*H/(W*min(rear,right)),4))
    print('Right side brake loss: yaw demand Nm',round(2*b/1000*H,3))
for mode in ('D2','D2_reach','sizing_only'):
    limits(mode,*(float(M[mode][k]) for k in ('kg','x','y','z')),229)
g60=read(g,'custom_ledger')
for r in read(g,'custom_centers'):
    if r['scenario']=='custom':
        if r['pose']=='park':assert abs(moment(g60[:4])[0]-float(r['kg']))<1e-6
        limits('G60 '+r['pose'],*(float(r[k])for k in ('kg','x','y','z')),231)
cost=read(g,'BOM_delta')
for r in cost:
    if r['ref_USD']!='TBD':
        assert abs(Decimal(r['stock_qty'])*Decimal(r['ref_USD'])-Decimal(r['reference_ext_USD']))<=Decimal('.005')
def book(scope):
    items=[r for r in cost if r['scope']==scope]
    openlines=sum(r['ref_USD']=='TBD' for r in items)
    return sum(Decimal(r['reference_ext_USD'])for r in items if r['ref_USD']!='TBD'),openlines
for k in sorted(set(r['scope']for r in cost)):print('G60',k,'USD references, TBD lines',*book(k))
assert sum(book(k)[0]for k in ('frame','rack','rolling'))==Decimal('1983.85')
print('At 2% grade + .05g, adverse extended CG shift from allocation grid:')
m,x,y,z=[float(M['D2_reach'][k])for k in ('kg','x','y','z')]
limits('D2_reach +24 -24',m,x+24,y-24,z,229)
P={r['ref']:Decimal(r['reference_ext_USD'])for r in cost if r['ref_USD']!='TBD'}
print('Motor reference delta USD',P['CubeMars AK60-39 V3.0']-P['RobStride 03'])
parts={r['id']:r for r in lower}
for side in ('LF','RF','LB','RB'):
    def span(key,axis):return [float(parts[side+'_'+key][k]) for k in (axis,axis.upper())]
    def middle(key,axis):return sum(span(key,axis))/2
    c=middle('tire','z')
    roof=c-12.5+28.3
    excess=span('key','z')[1]-roof
    assert abs(excess-.7)<1.e-5
    y0,y1,y2=[abs(middle(p,'y'))for p in ('bearing0','bearing1','tire')]
    assert abs((y2-y1)-39.5)<1.e-5
    assert abs((y1-y0)-23)<1.e-5
    ratio=(y2-y0)/(y1-y0)
print('Four roof excesses mm',round(excess,3),'single-key excess volume',round(excess*46*8,2),'mm3')
print('Opposed nominal/min gap mm',*(round(2*(154-69.1-76-i),2)for i in [0,2]))
print('Square face corner radial pitch displacement mm',round(hypot(.1,.1),4))
print('Outer and inner ratios',round(ratio,4),round(1-ratio,4))
print('Illustrative 2100 N vertical plus 25 Nm wheel torque: outer reaction N',round(ratio*hypot(2100,25/.075),1))
print('Gear product and 25 Nm ceiling at 35 rpm (Nm, W)',round(.470*100*.65,2),round(25*pi*35/30,2))
print('Wheel travel at 2.4 degrees play (mm)',round(75*pi*2.4/180,3))
print('S58 selected price references only, USD',4*(Decimal('65.46')+Decimal('56.11')+2*Decimal('14.60')))
print('Industrial reference incl cables USD',4*(1187+34),4*(1404+34))
print('No procurement, braking, payload or release credit.')

