# SPDX-License-Identifier: MIT
"""L25 alternative only. Standard library arithmetic and independent occurrence audit."""
import csv, math, zipfile
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'L25'
def table(k):
    return list(csv.DictReader((p/(k+'.csv')).read_text().splitlines()))
def ids(k):
    with zipfile.ZipFile(p/(k+'.zip')) as src:
        return set(src.read('order.txt').decode().splitlines())
def match(x,y):assert abs(x-float(y))<1e-6
head={i['cad_id']:float(i['kg']) for i in table('S46-joined-ids') if i['module'] in ('G46 collar','L24')}
vehicle=ids('S46')
print('Reference head kg',sum(head.values()))
for part,goal in [('doors','reference'),('trial','alternative')]:
    fresh=({r['id']:float(r['g'])/1000 for r in table('panel-mass') if r['fixture']=='0'} if part=='doors'
           else {r['id']:float(r['grams'])/1000 for r in table('capture-mass')})
    for row in table('S47-delta'):
        if row['group']!=part:continue
        key=row['id']
        if row['action']=='remove':
            vehicle.remove(key)
            match(-head.pop(key),row['kg_delta'])
        else:
            assert key not in vehicle
            vehicle.add(key)
            head[key]=fresh.pop(key)
            match(head[key],row['kg_delta'])
    assert not fresh and vehicle==ids(goal)
    print(goal,len(vehicle),round(sum(head.values()),6),'kg')
local=sum(float(t['mid_kg']) for t in table('L23-allowance') if t['group']!='drive_protection')
print('Mount + local provisions, upper kg excluding remote',.35,round(local,3),round(sum(head.values())+.35+local,6))
for r in table('bearing'):
    fr,fa,m,rpm=[float(r[k]) for k in ('Fr','Fa','M0','speed')]
    moment=m+fr*.0239
    radial=fr+moment/.030
    assert fa/radial<1.5
    p0=radial+.44*fa
    factor=16300/p0
    life=1e6*(10400/(3*(radial+.45*fa)))**(10/3)/(60*rpm)
    match(factor,r['fs']);match(life,r['hours'])
    print('Fr, rpm, bearing moment Nm, P0 N, static factor, L10 hours, delay deg',
          fr,rpm,round(moment,3),round(p0,3),round(factor,4),round(life),rpm*6*.15)
print('80:1 rated rpm, strict dynamic speed boundary rpm, torque sensitivity Nm, factory lower bound V',
      2000/80,37.5/10,56/10,max(48*.9,44))
for r in table('arrest'):
    gap,c,w=[float(r[k]) for k in ('gap','crush','contact_mm')]
    peak=242*(gap+c)/(.5*c)
    force=peak+62.32/.076
    stress=force*7/(w*3.3**2/6)
    match(stress,r['upper_lip_MPa'])
    if (gap,c,w)==(1.2,.1,10):
        print('Peak N, local N, top strip MPa, one tie MPa',round(peak),round(force),round(stress,2),round(force/14.2,2))
# Corner cut through the nominal 18 mm bore, 14 by 14.6 straight connector.
x=math.sqrt(9**2-7.3**2)
def quad(t):return .5*(t*math.sqrt(81-t*t)+81*math.asin(t/9))
vol=4*((7-x)*7.3-quad(7)+quad(x))*(942-887.2)
print('IDC diagonal mm, overlap mm3',round(math.hypot(14,14.6),4),round(vol,4))
for d in (6,10.5,13):
    cases=[int(t['clashes']) for t in table('entry') if t['label']=='R42' and float(t['id'].split('_')[-1])*2==d]
    print('Gauge OD, inner radius, tabulated clashes +Y/-X/-Y/+X',d,42-d*.5,cases)
print('No operation, component release or physical qualification.')
