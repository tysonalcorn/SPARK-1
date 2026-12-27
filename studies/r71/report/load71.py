# SPDX-License-Identifier: MIT
"""G70 nominal screens only. Receives the results directory. All dimensions in mm."""
import csv, math, itertools, sys
from pathlib import Path
p=Path(sys.argv[1])
def rows(tag):
    with (p/(tag+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def ck(x,y):
    assert abs(x-float(y))<.00001,(x,y)
# Direct bolt reactions, using the bilinear null mode to impose zero force at a missing bolt.
pts=list(itertools.product((-22,22),(-11,11)))
cap=11600
adverse=0
cases=rows('joint')
for r in cases:
    F=float(r['F']); L=int(r['y_contact'])-173; H=int(r['brake'])/.075
    lost=int(r['lost']); f=float(r['pry'])
    a=[-F/4-120*H*x/1936-F*L*y/484 for x,y in pts]
    if lost>=0:
        x0,y0=pts[lost]
        a=[n-a[lost]*x*y/(x0*y0) for n,(x,y) in zip(a,pts)]
    live=[(x,y,n) for i,((x,y),n) in enumerate(zip(pts,a)) if i!=lost]
    m=len(live)
    cx,cy=[sum(t[i] for t in live)/m for i in (0,1)]
    J=H*(L-cy)/sum((x-cx)**2+(y-cy)**2 for x,y,_ in live)
    eq=max(math.hypot(.6*cap+f*max(n,0),math.sqrt(3)*math.hypot(H/m+J*(y-cy),J*(x-cx))) for x,y,n in live)
    ck(eq,r['combined'])
    if L==84 and lost>=0 and 863<F<864: adverse=max(adverse,eq)
assert len(cases)==200 and adverse>cap
print('%d joint rows. At 863 N tread edge, worst missing-bolt %.3f kN vs %.2f kN assumed proof'%(len(cases),adverse/1000,cap/1000))
def remaining(F,Y):
    t=10.55; B=59.5; e=Y-219.5; h=26.5
    inv=64/math.pi
    flex=inv*F*(e*(B/3+t)-t*t/2)/(205000*20**4)
    arm=inv*F*(1+e/B)*h**2*(.5+h/(3*B))/(70000*(37.6**4-32**4))
    return .05-.020-30*11.5e-6*40-45*(flex+arm)
for r in rows('nose_tilt'):
    ck(remaining(float(r['F']),float(r['y'])),r['remaining_30K'])
a,b=(remaining(863.02079573,y) for y in (232,257))
print('Nose alternative at 863 N. Center %.6f mm, edge %.6f mm. Modeled margin vanishes %.3f mm off center'%(a,b,25*a/(a-b)))
Z=dict(RS03=.92,output=0,plug=0,armature=0,field=1.1,pigtail=0,BTH=1.238,B1=.0676,B2=.0676)
Al={'inner_cap','motorplate','outer_cap','rim','bearing_block'}
k=sum(Z.get(r['id'],float(r['mm3'])*(2.81 if r['id'] in Al else 7.85)/1e6)for r in rows('station'))
gross=137.14526796-17.93656-.016972+4*(k+.45)
print('Station %.6f kg, with growth total %.6f kg. Relative to B44 %+.3f kg, G69 P/H %+.3f / %+.3f kg'%(k,gross,gross-137.14526796,gross-160.25534952,gross-159.23989952))
prices=rows('BOM')
def bill(cur):
    return sum(float(t['price'])*int(t['four_count'])for t in prices if t['price']!='open' and t['currency']==cur)
assert sum(t['price']=='open'for t in prices)==21
print('Stock USD %.2f plus EUR %.2f, 21 open lines'%(bill('USD'),bill('EUR')))
for r in rows('comparable'):
    if float(r['provision_each'])!=.45: continue
    b=r['band']
    ck(gross,r['g70_kg'])
    hours=sum(float(t[b+'_h'])*int(t['times']) for t in rows('effort'))
    base=float(r['common_USD'])+bill('USD')+89
    total=base+hours*(90 if b=='lo' else 135)
    ck(total,r['G70_partial_USD'])
    print('%s USD %.2f including %.1f h for four, USD %.2f at uniform $90/h, excl EUR and unquoted lines'%(b,total,hours,base+hours*90))
for r in rows('coil_budget'):
    if float(r['W_each'])!=17:continue
    D=float(r['base_D'])
    W=666.835472
    D1=D-(80-68)*111/(60*.89)
    ck(D1,r['new_D']);ck(W-1.05*D1,r['reserve_D'])
    print('%s drive base raw %+.2f Wh, with 5%% %+.2f Wh, G70 coil change raw %+.2f Wh, with 5%% %+.2f Wh'%(r['case'],W-D,W-1.05*D,W-D1,W-1.05*D1))
door=[r for r in rows('door') if (r['clear'],r['hinge'],r['direction'],r['tool'],r['angled'],r['drag'],r['mode'])==('812.8','-1','-1','lever','1','0.12','motion')]
assert [int(r['under_both'])for r in door]==[90,0,0]
print('Separate earlier angled pull, drag 0.12. Uniform both limits met 90/90, either split 0/90. No full door pass.')
