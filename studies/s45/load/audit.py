# SPDX-License-Identifier: MIT
"""SPARK-1 S45 gravity audit. Digital comparisons only. Python 3.10+, standard library."""
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from io import BytesIO, StringIO
from math import radians,cos,sin,acos,atan2,degrees,isfinite
import hashlib,csv,sys
here=Path(__file__).resolve().parent
def read(b): return list(csv.DictReader(StringIO(b.decode())))
def save(name,rows):
    with open(here/(name+'.csv'),'w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])+['release'],lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:round(v,9) if isinstance(v,float) else v for k,v in r.items()}|dict(release=0))
def src(path,key):
    b=Path(path).read_bytes()
    assert hashlib.sha256(b).hexdigest()==key
    return ZipFile(BytesIO(b))
s,g,l=sys.argv[1:4]
S=src(s,'5b68234932cc2e390193e97f962005e94a8d71c871726e8f0b0200230c398dc6')
G=src(g,'c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a')
L=src(l,'9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb')
def sr(k):return S.read('studies/s44/'+k)
def gr(k):return read(G.read('studies/g44/results/'+k+'.csv'))
def rows(k):return read(sr(k+'.csv'))
def index(a):
    q={r['id']:r for r in a};assert len(q)==len(a)
    return q
def xyz(r):return [float(r[k]) for k in 'xyz']
def item(i,kind,m,p,note):
    assert all(map(isfinite,[m,*p]))
    return dict(id=i,group=kind,kg=m,x=p[0],y=p[1],z=p[2],basis=note)
def total(a):
    m=sum(r['kg'] for r in a)
    return dict(kg=m,**{k:sum(r['kg']*r[k] for r in a)/m for k in 'xyz'})
def vec(q):return [q['kg']]+[q['kg']*q[k] for k in 'xyz']
fixture=read(L.read('mass.csv'))
assert L.read('joint.zip')==sr('results/joint.zip')
j=ZipFile(BytesIO(L.read('joint.zip'))).read('order.txt').decode().splitlines()
a=[r for r in rows('masswork/installed44') if r['module']!='L21']
h=read(L.read('centres.csv'))
assert len(j)==len(set(j))==len(a)+len(h)==1964 and set(j)==set(index(a+h))
assert len(h)==710
hb=index([r for r in fixture if r['id'] in index(h)])
head=[item(r['id'],'L22',float(r['g'])/1000,xyz(r),hb[r['id']]['material']) for r in h]
print('head',total(head))
trim=[r for r in a if r['id'].startswith(('bezel_arm_M3','bezel_bar','trim_forearm'))]
old={r['id'].split('-',1)[1]:r for r in a if r['module']=='06-arm'}
assert len(old)==130 and len(trim)==7
ret=[r for r in a if r['module']!='06-arm' and r not in trim]
cw=rows('results/N40-crosswalk')
retire={r['id'] for r in cw if r['action']=='remove'}
new=[item(r['id'],'N40',float(r['kg']),xyz(r),'S44 alternate only') for r in cw if r['action']=='add']
assert len(retire)==23 and len(new)==27 and retire<=set(index(ret))
deltas=read((here/'add.csv').read_bytes())
for r in index(deltas).values():
    assert r['scope'] in ('ALL','OLD','OEM','B60','N40','FOUR') and r['note'] and float(r['kg'])!=0
def ph(u):return complex(cos(radians(u)),sin(radians(u)))
shoulder=complex(-12.6,930)
def ik(x,z,p,dx,dz):
    w=complex(x,z)-complex(dx,dz)*ph(p)-shoulder
    b=acos((abs(w)**2-315**2-305**2)/(2*315*305))
    q=atan2(w.imag,w.real)-atan2(305*sin(b),315+305*cos(b))
    return degrees(q),degrees(q+b),p
poses={'park':(-115,10,-76),'pull_down0.0':ik(631,1016,0,174,0),'button1371.6':ik(453,1371.6,0,194,12),'tray6':ik(475,843,-90,174,0),'dock1012':ik(432,810,-90,174,0)}
grip={'park':(.5,[-12.6,-265,930]),'tray6':(.5,[475,-263,836]),'dock1012':(.085,[470,-263,780])}
el=index(gr('elbow')); cuff=index(gr('cowl_palm')); ck=index(gr('cheek'))
gref=gr('arm_mass');tasks=gr('final_tasks')
def midy(r):
    b=list(map(float,r['bounds'].split()))
    return (b[1]+b[4])/2
def arm(estimate,pose):
    theta=poses[pose]
    E=shoulder+315*ph(theta[0]);P=[shoulder,E,E+305*ph(theta[1])]
    out=[]
    def add(k,kg,pos,y,note):
        out.append(item(k,'G44',kg,[pos.real,y,pos.imag],note))
    for r in gref:
        if r['estimate']!=estimate or r['elbow']!='80':continue
        k=r['id'];i=int(r['link']);m=float(r['mass_kg'])
        pos=P[i]+complex(float(r['local_x']),float(r['local_z']))*ph(theta[i])
        if k in old and i==-1:
            x,y,z=xyz(old[k]);add(k,m,complex(x,z),y,'S44 fixed station, G44 mass')
        elif k in el or k in old:
            y=midy(el[k]) if k in el else float(old[k]['y'])
            if k.startswith(('G28_E_case','G28_E_out')):
                assert abs(m-float(el[k]['mm3'])*7.85e-6)<1e-8
            add(k,m,pos,y,'G44 station, Y interval centre for revised geometry')
        elif k=='forearm_skin':
            for t in trim:
                x,y,z=xyz(t)
                pp=E+(complex(x,z)-(shoulder+315*ph(-115)))*ph(theta[1]-10)
                add(t['id'],float(t['mid_g'])/1000,pp,y,'S44 metal and shell, carried once')
            m-=sum(float(t['mid_g']) for t in trim)/1000
            if m>0:add('skin_extra',m,E+169*ph(theta[1]),-265,'adverse allowance')
        elif k=='elbow_cowl':
            for u,t in cuff.items():
                if u.startswith('cuff'):
                    w=float(t['mm3'])*1.27e-6;m-=w
                    add(u,w,E,midy(t),'PETG proxy, XZ on elbow')
            if m>0:add('cuff_extra',m,E,-265,'adverse allowance')
        elif k=='palm_jaws':
            for u,d in [('hi',1),('lo',-1)]:
                add(u,m/2,P[2]+complex(173,25*d)*ph(theta[2]),-263,'joint allowance split evenly, park gap 42')
        elif k=='wrist_sensor_plate':
            w=float(ck['adapter']['mm3'])*2.70e-6
            add('adapter',w,P[2]+45*ph(theta[2]),midy(ck['adapter']),'aluminium proxy inside wrist allowance')
            add('sensor_balance',m-w,pos,-263,'unmodeled wrist balance')
        elif k.startswith('PGE_'):add('body',m,pos,-263,'PGE reserve only, brake and interface TBD')
        else:
            assert k in ('upper_wires','fore_wires','wrist_plug','retention_allowance')
            add(k,m,pos,-265,'debited from S44 growth')
    for k,t in ck.items():
        if k=='adapter':continue
        plastic=k=='cheek'
        pos=P[2]+(100 if plastic else complex(50,int(k.split('_')[-1])*9))*ph(theta[2])
        add(k,float(t['mm3'])*(1.27e-6 if plastic else 7.85e-6),pos,midy(t),'cheek plastic or M2.5 steel')
    expected=float(next(r['arm_total'] for r in tasks if r['estimate']==estimate))
    assert abs(total(out)['kg']-expected)<1e-6
    return out
print('arm',total(arm('planning','park')))
def local(k,d):
    b=(here/k).read_bytes()
    assert hashlib.sha256(b).hexdigest()==d
    return read(b)
wheel=[item(r['id'],'W45',float(r['kg']),xyz(r),r['material']+' P30 volume allocation, hub hardware by material') for r in local('caster.csv','4712b895902e3a40de847a7050d4fe345e29d2ac83eb3e2a226a1aa0cf7cfeb0')]
keel=[item(r['id'],'keel',float(r['signed_g'])/1000,xyz(r),'signed change to S44') for r in local('keel.csv','029df91ea24a5fd3207ce1c619a9cade5e19d388c7ecc1b705d026ebe7b69272')]
retired=[r['id'] for r in ret if r['module']=='02-carriers' and r['id'].endswith(('_sweep','_tool','_stem'))]
assert len(retired)==12 and len(wheel)==84 and abs(total(wheel)['kg']-2.336584)<1e-6
print('W45',total(wheel),'keel',total(keel))
def base(name):
    q={'UPPER':[],'OEM':[item('OEM','lower',60,[0,0,103],'Hermes rejected')],'OLD':[],
       'FOUR':[item('wheels','lower',20,[-8,0,67.5],'4 x 5 kg hypothetical'),item('floor','lower',5.3,[26,0,85.5],'hypothetical'),item('bay','lower',20,[0,0,205],'complete lower allowance')]}
    return q[name]
def fixed(pack,level,model,adverse,apply,plain=False):
    q=head.copy()+base(model)
    if apply:
        if model=='OLD':q+=wheel
        q+=[r for r in keel if r['kg']>0]
    for r in ret:
        k=r['id']
        if apply and (k in retired or k=='1711-S25_perch'):continue
        if r['module']=='02-carriers' and model!='OLD':continue
        if pack=='N40' and k in retire:continue
        q.append(item(k,r['module'],float(r[level+'_g'])/1000,xyz(r),r['notes']))
    if pack=='N40':q+=new
    for r in rows('masswork/growth44'):
        k=r['id']
        debit=0 if plain else {'loom':.345 if adverse else .23,'arrest':.27 if adverse else .18}.get(k,0)
        q.append(item('reserve_'+k,'growth',float(r[level+'_g'])/1000-debit,xyz(r),'balance after arm allocations'))
    q.append(item('neck_extra','growth',.5,[0,0,940],'includes pigtails and uncertain safety hardware'))
    if apply:
        # Shared 85 g parked allocation includes the fixed key. No release of the cable.
        fixed_key=next(r['kg'] for r in q if r['id']=='1859-H27_key')
        sleeve=next(r['kg'] for r in q if r['id']=='1702-S25_sleeve')
        q.extend([item('offset_T','USB',.030,[137,-263,525],'G44 handle proxy'),
                  item('local_dummy','USB',.055-sleeve-fixed_key,[172,-263,495],'local holder balance after key and sleeve, cable already in loom')])
        for r in deltas:
            if r['scope'] in ('ALL',model,pack):q.append(item(r['id'],'delta',float(r['kg']),xyz(r),r['note']))
    index(q)
    return q
for pack in ('B60','N40'):
    raw=total(fixed(pack,'mid','OEM',False,False,True)+[item(r['id'],'former',float(r['mid_g'])/1000,xyz(r),'S44') for r in list(old.values())+trim])
    check=next(r for r in rows('results/L22-transfer') if r['pack']==pack and r['pose']=='parked_empty' and r['added_head_kg']=='0.5')
    print('S44 check',pack,raw)
    assert max(abs(raw[k]-float(check[k])) for k in raw)<2e-5,(raw,check)
def summary(q):
    t=total(q);w=t['kg']*9.80665
    return t|dict(gravity_N=w,Mx_Nm=-t['y']*w/1000,My_Nm=t['x']*w/1000,z300_kgm=(t['z']-300)*t['kg']/1000)
groups=[];ledger=[];checks=[];cases=[];counts=[]
ir=gr('integrated_mass')
for level in ('low','mid','high'):
    bad=level=='high';estimate='adverse' if bad else 'planning'
    for pack in ('B60','N40'):
        for model in ('UPPER','OLD','OEM','FOUR'):
            q=fixed(pack,level,model,bad,True)
            for pose in poses:
                swing=arm(estimate,pose)
                if level=='mid' and pose=='park' and model=='OLD':
                    parts=q+swing;index(parts)
                    for i in parts:ledger.append(dict(pack=pack,**i))
                    for kind,n in Counter(r['group'] for r in parts).items():
                        sub=[r for r in parts if r['group']==kind]
                        groups.append(dict(pack=pack,group=kind,lines=n,**summary(sub)) if abs(sum(t['kg'] for t in sub))>1e-10 else dict(pack=pack,group=kind,lines=n,kg=0))
                    print(pack,'full OLD no object',total(parts))
                for load in ('task','common','empty'):
                    w,p=grip.get(pose,(0,[0]*3))
                    if load=='common':w,p=grip['park']
                    if load=='empty':w=0
                    parts=q+swing
                    if pose=='dock1012':
                        # Relocate the loose handle stock without moving the fixed H27 key.
                        members=['offset_T','1702-S25_sleeve','local_dummy']
                        hand=sum(r['kg'] for r in q if r['id'] in members)
                        parts=[r for r in parts if r['id'] not in members]+[item('carried','USB',hand,[470,-263,780],'held group')]
                        if load=='task':
                            # 85 g hand challenge at station including incremental released-tail allowance.
                            w=.085-hand
                    tot=summary(parts+[item('obj','prop',w,p,'case')])
                    cases.append(dict(model=model,pack=pack,level=level,pose=pose,load=load,prop_kg=w,**tot))
                    if level=='mid' and pose in ('park','button1371.6') and load=='common':print(model,pack,pose,*[round(x,4)for x in list(tot.values())[:4]])
            if model=='OEM':
                for pose in poses:
                    # Reproduce G44 nominal first moments (point approximations) independently.
                    cp=next(r for r in gr('pose_change') if r['name']==pose and r['estimate']==estimate)
                    ref=next(r for r in ir if r['pose']==pose and r['pack']==pack and r['berth']=='fixed_centre' and r['level']==level and r['model']=='Hermes' and r['load']=='common')
                    t=next(r for r in tasks if r['estimate']==estimate)
                    mv=float(t['moving']); fix=float(t['arm_total'])-mv
                    calc=fixed('B60',level,model,bad,False)+[item('mv','pt',mv,[float(cp['point_x_mm']),-265,float(cp['point_z_mm'])],'G44'),item('fix','pt',fix+.5,[-12.6,-265,930],'G44')]
                    if pack=='N40':
                        calc+=[item('out','pt',-12.5,[50,0,322.5],'B60'),item('in','pt',11.1,[50,0,322.5],'N40')]
                    # L22 source puts 0.5 kg contingency at 920. S44-transfer and this study use 940.
                    next(r for r in calc if r['id']=='neck_extra')['z']=920
                    t2=total(calc)
                    error=max(abs(t2[k]-float(ref[kk]))for k,kk in zip(('kg','x','y','z'),('mass','X','Y','Z')))
                    checks.append(dict(pack=pack,level=level,pose=pose,replicated_error_max=error,kg=t2['kg'],z=t2['z']))
print('validation',max(i['replicated_error_max']for i in checks))
assert max(i['replicated_error_max']for i in checks)<1e-4
save('ledger',ledger); save('cases',cases); save('modules',groups); save('replay',checks)
# Map parked mass rows to the integrated neutral station IDs. The two packs are mutually exclusive.
paths=[];totals=[]
for pack in ('B60','N40'):
    pairs=[r for r in ledger if r['pack']==pack and r['group']!='delta']
    ids=set()
    for r in pairs:
        k=r['id'];source=k
        if r['group']=='G44':
            if k in el:source=k
            elif k in cuff or k in ck:source='G44_'+k
            elif k in old:source=old[k]['id']
            elif k not in set(j):source=''
        if k=='offset_T':source='G44_USB_grip'
        if r['group']=='growth' or k=='local_dummy':source=''
        if source:
            assert source not in ids,source
            ids.add(source)
        paths.append(dict(pack=pack,source_id=source,ledger_id=k,group=r['group'],kg=r['kg']))
    expected=set(j)-{r['id'] for k,r in old.items() if k in el or k.startswith(('G28_E_','G23_palm','H27_finger'))}
    expected.update(el);expected.update(['G44_'+k for k in list(cuff)+list(ck)]+['G44_USB_grip'])
    assert len(expected)==1984
    expected.difference_update(retired+['1711-S25_perch'])
    expected.update(r['id'] for r in wheel+keel if r['kg']>0)
    if pack=='N40':
        expected.difference_update(retire);expected.update(r['id'] for r in new)
    assert ids==expected,(ids-expected,expected-ids)
    print(pack,'S45 before add.csv',len(ids),'modeled,',len(pairs)-len(ids),'other mass rows')
    for typ in ['OLD','UPPER','FOUR','OEM']:
        for pose in ('park','button1371.6','tray6','pull_down0.0','dock1012'):
            for mode in ('common','task','empty'):
                u=[r for r in cases if r['model']==typ and r['pack']==pack and r['pose']==pose and r['load']==mode]
                a,b,c=u
                assert a['kg']<b['kg']<c['kg']
                totals.append(dict(pack=pack,model=typ,pose=pose,load=mode,low_kg=a['kg'],mid_kg=b['kg'],high_kg=c['kg'],
                   mid_x=b['x'],mid_y=b['y'],mid_z=b['z'],weight_N=b['gravity_N'],Mx_Nm=b['Mx_Nm'],My_Nm=b['My_Nm'],
                   gap110_only_for_OEM_or_FOUR=(110-b['kg'])if typ in ('FOUR','OEM') else '',
                   J_above300_only_for_OEM=b['z300_kgm']if typ=='OEM'else ''))
    group=[r for r in ledger if r['pack']==pack]
    assert len(index(group))==len(group)
    for k,v in total(group).items():assert abs(v-next(r[k] for r in cases if r['pack']==pack and r['model']=='OLD' and r['load']=='empty' and r['pose']=='park' and r['level']=='mid'))<1e-5
save('cad-map',paths);save('decision',totals)
# Audit the gravity arm station independently from the task table. Bias from hardware proxies is reported, not tuned away.
loadtests=[]
for est in ('planning','adverse'):
    for pose in poses:
        a=arm(est,pose)
        mass=total(a)
        x,y,z=xyz(mass)
        axis_m=9.80665*mass['kg']*(x+12.6)/1000
        loadtests.append(dict(estimate=est,pose=pose,**mass,station_vertical_N=mass['kg']*9.80665,gravity_arm_only_Nm=axis_m,
          fixed_root_kg=sum(r['kg'] for r in a if r['id'] in old and next(u['link'] for u in gref if u['id']==r['id'] and u['elbow']=='80')=='-1'),
          actuator_gauge_kg=sum(r['kg'] for r in a if r['id'].endswith('_gauge')),
          elbow_screws_kg=sum(r['kg'] for r in a if r['id'].startswith(('G28_E_case','G28_E_out'))),
          cheek_and_screws_kg=sum(r['kg'] for r in a if r['id'].startswith('cheek')),
          reserve_grip_kg=sum(r['kg'] for r in a if r['id'] in ('hi','lo','body','adapter','sensor_balance')),
          restraint_kg=next(r['kg'] for r in a if r['id']=='retention_allowance')))
save('arm-stations',loadtests)
