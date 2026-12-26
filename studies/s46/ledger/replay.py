# SPDX-License-Identifier: MIT
"""Parked S46 / HJ2-80 mass reconciliation. Digital review only. Python 3.10+."""
from collections import defaultdict
from csv import DictReader, DictWriter
from itertools import product
from hashlib import sha256
from pathlib import Path
from math import isfinite, sqrt, hypot
import re

ROOT = Path(__file__).resolve().parent
G = 9.80665
def table(name):
    with (ROOT/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(DictReader(f))
def write(name,rows):
    with (ROOT/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=DictWriter(f,list(rows[0])+['release'],lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(v,10) if isinstance(v,float) else v for k,v in r.items()}|{'release':0})
def count(a,expected):
    if len(a)!=expected:raise ValueError((len(a),expected))
    return a
def idx(a,key='id'):return count({r[key]:r for r in a},len(a))
def load(name):return table('input/'+name)
def norm(k):return re.sub(r'^\d+-','',k)
for p in table('source-pins'):
    if not p['extract']:continue
    path=ROOT/'input'/p['extract']
    if sha256(path.read_bytes()).hexdigest()!=p['extract_SHA256']:raise ValueError(path.name)
    count(load(path.stem),int(p['input_rows']))

def point(m,x,y,z):
    v=tuple(float(m)*float(q)for q in [1,x,y,z])
    if not all(map(isfinite,v)):raise ValueError(v)
    return v
def row(r,f='kg'):return point(float(r[f])/(1000 if f=='g' or f.endswith('_g') else 1),r['x'],r['y'],r['z'])
def tot(v):return tuple(sum(a)for a in zip(*v,strict=True))
def neg(v):return tuple(-x for x in v)
def out(v):
    m,X,Y,Z=v
    return dict(kg=m,x=X/m if m else '',y=Y/m if m else '',z=Z/m if m else '',
                weight_N=m*G,Mx_Nm=-Y*G*.001,My_Nm=X*G*.001)
def check(a,b,tol=5e-5):
    if max(abs(x-y)for x,y in zip(a,b,strict=True))>tol:raise ValueError((a,b))
def support(v):
    m,x,y,z=v
    front=(x/m+202)/378
    right=(236-y/m)/472
    low=max(front+right-1,0)
    high=min(front,right)
    radius=.0675
    lip=.00635
    lever=sqrt(lip*(2*radius-lip))
    limit=(23.6/(1.5*m*G)-.055*radius/4)/lever
    return dict(front_fraction=front,right_fraction=right,FR_min=low,FR_max=high,
                FR_loss_miss_mm=2*low/hypot(1/189,1/236),FR_limit_23p6=limit,
                FR_max_lip_Nm=1.5*m*G*(high*lever+.055*radius/4))
def delta(rows):return tot([row(r)for r in rows]) if rows else (0,0,0,0)

# A signed adjustment changes only stationary moments. It never grants a load rating.
extra=table('adjustments')
for r in extra:
    if not r['id'].strip() or not r['note'].strip() or not row(r)[0]:raise ValueError(r)
idx(extra)
guard=[dict(id='panel-'+r['id'],kg=float(r['g'])/1000,**{k:r[k]for k in 'xyz'},
            note='G46 fitted only. Retire J24_door'+r['id'][-1] if r['id'].startswith('remove') else 'G46 fitted panel. No service tabs')
       for r in load('G46-guard') if r['fixture']=='0']
count(guard,32)
write('guard-option',guard)
head=idx(load('L24-centres'))
pre=idx(load('G46-L24-pre'))
hm=idx(load('L24-mass'))
check(tot([row(r,'g')for r in head.values()]),tot([point(float(hm[k]['grams'])/1000,*[v[j]for j in 'xyz'])for k,v in head.items()]))
if [k for k in head if head[k]!=pre[k]]!=['rotor']:raise ValueError('head delta changed')
rotor_delta=tot([row(head['rotor'],'g'),neg(row(pre['rotor'],'g'))])
s=idx(load('S45-ledger'))
smap=idx(load('S45-cad-map'),'ledger_id')
ref=load('S45-cases')
ret=idx(load('S44-installed'))
assert set(ret)==set(idx(load('EE46-retire')))
ee=[r for r in load('EE46-parts')if r['group'] not in ('bed','fixture')]
supervision=[point(.85,0,0,540),point(.45,0,0,441)]
eeref=idx(load('EE46-change'),'group')
check(neg(tot([row(s[k]) for k in ret])),row(eeref['retire']))
check(tot([row(r,'g')for r in ee]),row(eeref['include']))
check(tot(supervision),row(eeref['supervision']))
met=load('G46-metal')
gear=idx(load('G46-gear'))
for r in met:
    if r['material'] in ('steel','aluminum'):
        d=7.85 if r['material']=='steel' else 2.7
        assert abs(float(gear[r['id']]['mm3'])*d*1e-6-float(r['kg']))<1e-7
floor=tot([point(5.3,26,0,85.5),neg(delta(load('G45-support')))])
# Retain only the old unallocated remainder. These first moments are residual accounting.
allow=load('L23-allowance')
oldhead=tot([row(r) for r in s.values()if r['group']=='L22'])
volume=idx(load('G46-vehicle'))
ledger=[]
def add(k,cad,mob,cat,vec,evidence):
    ledger.append(dict(id=k,cad_id=norm(cad),module=mob,basis=cat,**out(vec),evidence=evidence))
for k,r in s.items():
    if k in ret or r['group'] in ('W45','02-carriers','L22','delta')or k=='neck_extra':continue
    cad=smap[k]['source_id']
    basis='inherited' if cad else 'reserve'
    if not row(r)[0]:basis='covered_or_gauge'
    if k in ('G28_S_gauge','G28_E_gauge','G28_W_gauge'):basis='actuator_reference'
    if k in ('body','hi','lo','offset_T'):basis='component_allowance'
    v=row(r)
    note=r['basis']
    if 'old-'+k in s:
        # Preserve the signed correction to the old S45 row, including its original factors.
        v=tot([v,row(s['old-'+k]),row(s['new-'+k])])
        note+=' + S45 signed styling change'
    if k=='reserve_thermal':
        v=tot([v,point(-.15,0,0,600)])
        note='Remaining body thermal budget after moving 150 g to neck'
    add('S45-'+k,cad,r['group'],basis,v,note)
assert sum('signed styling' in q['evidence']for q in ledger)==11
for k,r in head.items():
    t=hm[k]['material']
    cat={'catalog bound':'catalog_bound','steel gauge':'conditional_hub','L21':'inherited',
         'reserve':'component_allowance'}.get(t,'material_model')
    add('L24-'+k,k,'L24',cat,row(r,'g'),t)
for r in allow:
    k=r['group']
    add('L24-reserve-'+k,'','head provisions','reserve',
        point(r['mid_kg'],0,0,float(r['z'])+(16.5 if k=='motor_pigtails'else 0)),r['note'])
for r in ee:
    k=r['id']
    cat='material_model'
    if k=='H20' or k.startswith('ESX_'):cat='supplier_reference'
    elif r['stock'] in ['module','rail','harness','housing']:cat='component_allowance'
    elif float(r['g'])==0:cat='covered_or_gauge'
    add('EE46-'+k,k,'EE46 '+r['group'],cat,row(r,'g'),r['stock'])
for i,t in enumerate(supervision):add('supervision-'+str(i),'','EE46 supervision','reserve',t,'Unmodeled electrical margin, separate from ESX units')
for r in met:
    k=r['id']
    basis={'roller':'component_allowance','carry envelope':'covered_or_gauge'}.get(r['material'],'material_model')
    add('G46-'+k,k,'G46 backing',basis,row(r),r['material'])
add('floor balance','','floor remainder','reserve',floor,'5.300 kg floor minus old 2.7095294 kg support. Effective location only')
for x,y in product([-202,176],[-236,236]):
    add('wheel_%d_%d'%(x,y),'','wheel stations','placeholder',point(5,x,y,67.5),'Motor, hub, tread and plugs. Unknown assembled mass')
add('traction','','drive bay','placeholder',point(20,0,0,205),'Includes separate traction source, controllers, protection, braking and cabling. No proven fit')
add('object','','challenge','load',point(.5,-12.6,-265,930),'Shoulder challenge only. No object on pictured arm')
for r in extra:add('edit-'+r['id'],'','signed adjustments','edit',row(r),r['note'])
idx(ledger)
seen=idx([r for r in ledger if r['cad_id']],'cad_id')
assert seen.keys()==volume.keys() and len(volume)==2010
write('parked',ledger)
def group(key):
    groups=defaultdict(list)
    for r in ledger:groups[r[key]].append(r)
    return [{key:k,'rows':len(vals),'cad_ids':sum(bool(r['cad_id'])for r in vals),
             **out(tot(row(r) if r['kg'] else (0,0,0,0) for r in vals))} for k,vals in groups.items()]
write('modules',group('module'))
write('basis',group('basis'))

# The grip increments move with the wrist. Leave all other late edits stationary.
from cmath import rect
from math import radians
def ph(angle):return rect(1,radians(angle))
sw=complex(-12.6,930)+315*ph(-115)+305*ph(10)
wrist={'park':(sw,-76),'pull_down0.0':(457+1016j,0),'button1371.6':(259+1359.6j,0),
       'tray6':(475+1017j,-90),'dock1012':(432+984j,-90)}
def change_at(pose):
    pts=[];w,ang=wrist[pose]
    for t in extra:
        if t['id'] in ('remove-G44_hi','remove-G44_lo','add-G46_hi','add-G46_lo'):
            q=w+(complex(float(t['x']),float(t['z']))-sw)*ph(ang+76)
            pts.append(point(t['kg'],q.real,t['y'],q.imag))
        else:pts.append(row(t))
    return tot(pts) if pts else (0,0,0,0)

def evaluate(r,w,b):
    level=r['level']
    shift={'low':.05,'mid':.15,'high':.30}[level]
    al=[point(q[level+'_kg'],0,0,float(q['z'])+(16.5 if q['group']=='motor_pigtails'else 0)) for q in allow]
    return tot([row(r),neg(oldhead),point(-.5,0,0,940),point(-shift,0,0,600),
        neg(tot(row(q,level+'_g')for q in ret.values())),
        tot(row(q,'g')for q in head.values()),*al,tot(row(q,'g')for q in ee),*supervision,
        delta(met),floor,point(w*4,-13,0,67.5),point(b,0,0,205),change_at(r["pose"])])
gref={(r['pose'],int(r['wheel']),int(r['bay'])):r for r in load('G46-reference') if r['shoulder']=='80'}
cases=[];replays=[]
for r,w,b in product(ref,[3,5,7],[12,20,28]):
    v=evaluate(r,w,b)
    nom=(r['level']=='mid'and r['load']=='task')
    if nom:
        # G46 preliminary head used a lighter rotor and the old cable placeholder height.
        pre_v=tot([v,neg(rotor_delta),(0,0,0,-.063*16.5),neg(change_at(r["pose"]))])
        prev=row(gref[r['pose'],w,b])
        check(pre_v,prev)
        replays.append(dict(pose=r['pose'],wheel=w,bay=b,reference=prev[0],replay=pre_v[0],
                       delta_kg=pre_v[0]-prev[0],max_delta_kg_mm=max(abs(x-y) for x,y in zip(pre_v[1:],prev[1:]))))
    if r['pose']=='park' and nom and w==5 and b==20:
        check(v,tot(row(t)for t in ledger if t['kg']))
        print('Parked, challenge',out(v),support(v))
        parked=v
    cases.append(dict(pose=r['pose'],load=r['load'],upper=r['level'],wheel_kg=w,bay_kg=b,
                      **out(v),gap_to_110_kg=110-v[0],**support(v)))
write('cases',cases)
write('replay',count(replays,45))
byid=idx(ledger)
views=[]
for tag,q in [
    ('Reference with 500 g shoulder challenge',parked),
    ('No external object',tot([parked,neg(row(byid['object']))])),
    ('No traction bay or wheel station allowances or external object',tot(row(t)for t in ledger if t['kg']and t['basis'] not in ('placeholder','load'))),
    ('No unallocated floor remainder',tot([parked,neg(floor)])),
    ('SL09 if hub included in catalog mass',tot([parked,neg(row(byid['L24-K24_SL09_hub']))])),
    ('One upper cart out, no payload, vehicle only',tot([parked,neg(row(byid['object'])),neg(row(eeref['moving subset']))])),
    ('One upper cart extended 300 mm before transfer, no payload',tot([parked,neg(row(byid['object'])),(0,300*float(eeref['moving subset']['kg']),0,0)])),
    ('GUARD OPTION ONCE against base without other edits',tot([parked,neg(delta(extra)),delta(guard)]))]:
    views.append(dict(sensitivity=tag,**out(q)))
write('bounds',views)
print('Adjustments',delta(extra))
print('Max replay difference kg mm', max(q['max_delta_kg_mm']for q in replays))
print('Conditional case range',min(t['kg']for t in cases),max(t['kg']for t in cases))

# Parallel index for the 2,034-ID panel version. These records must not be summed
# with parked.csv. It has exactly one rotor and no removable service tabs.
platform=idx(load('S46-platform'))
panel={r['id']:r for r in load('G46-guard')if r['fixture']=='0'}
ready={k:v for k,v in seen.items() if not k.startswith('J24_door')}
for k,r in panel.items():
    if k.startswith('remove'):
        check(neg(row(r,'g')),row(seen['J24_door'+k[-1]]),.00001)
        continue
    ready[k]=dict(id='G46-'+k,cad_id=k,module='G46 collar',basis='material_model',
                  **out(row(r,'g')),evidence='PETG 1.27' if k.endswith('_shell')else 'Steel 7.85')
assert ready.keys()==platform.keys() and len(ready)==2034
ordered=[ready[k] for k in platform]
check(tot(row(r)for r in ordered if r['kg']),tot([delta(guard),tot(row(r)for r in seen.values()if r['kg'])]))
write('platform-ids',ordered)
# Return the reserved mass for every baseline assembly only once. Distinct alternatives.
base=tot([parked,neg(delta(extra))])
variants=[]
for name,shift in [('reference',point(0,0,0,0)),('panel_only',delta(guard)),('as_adjusted',delta(extra))]:
    for obj in (0,.5):
        v=tot([base,shift,point(obj-.50,-12.6,-265,930)])
        variants.append(dict(case=name,object_kg=obj,**out(v),**support(v)))
write('decision',variants)
print('CAD accounts',len(seen),len(ready))
print('Platform geometric rows and attached allowances only',sum(v['kg'] for v in ordered))

# Frozen 2,035-ID shell and jaw fit. This is an alternative accounting of parked.csv.
finalids=idx(load('S46-full'))
edits=idx(load('S46-shell-mass'))
assert sum(1 for k in edits if k.startswith('remove-'))==8 and len(edits)==17
joined=ready.copy()
retired={}
for key,v in edits.items():
    if key.startswith('remove-'):retired[key[7:]]=joined.pop(key[7:])
for key,v in edits.items():
    if not key.startswith('add-'):continue
    name=key[4:]
    if name in joined:raise ValueError('duplicate '+name)
    material=row(v);comment='PETG solid planning comparison'
    group='S46 tray and cable'
    if name.startswith(('W9_','G46_')):
        old=name.replace('G46_','G44_')
        material=tot([row(retired[old]),row(edits['remove-'+old]),row(v)])
        comment='Inherited door or jaw allocation plus net solid PETG difference'
        group='S46 pods' if name.startswith('W9') else 'S46 jaws'
    joined[name]=dict(id='fit-'+name,cad_id=name,module=group,basis='study change',**out(material),evidence=comment)
assert joined.keys()==finalids.keys() and len(joined)==2035
write('joined-ids',[joined[k]for k in finalids])
fitted=tot([base,delta(guard),delta(edits.values())])
cad=tot(row(q)for q in joined.values()if q['kg'])
outside=tot(row(q)for q in ledger if not q['cad_id']and q['basis']!='edit')
check(fitted,tot([cad,outside]))
write('joined-summary',[r for r in cases if r['wheel_kg']==5 and r['bay_kg']==20 and
                         (r['load']=='task'or(r['load']=='empty' and r['pose']=='park'))])
print('2,035 frozen fit assigned to CAD IDs',cad[0],'other',outside[0],'parked with 500 g',out(fitted),support(fitted))
print('Signed parked edits versus frozen fit, kg and kg mm',tot([parked,neg(fitted)]))

