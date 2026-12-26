# SPDX-License-Identifier: MIT
"""Run from studies/s44 with python3 -B PATH_TO/load44.py SPARK-1-L21-review.zip."""
from pathlib import Path
import math,csv,sys,hashlib
from itertools import product
sys.path.insert(0,str(Path.cwd()))
import model as M
root=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def frozen(n,h):
    p=root/n
    assert digest(p)==h,n
    return list(csv.DictReader(p.open()))
def write(n,L):
    with (root/(n+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(L[0])+['release'],lineterminator='\n')
        w.writeheader()
        for r in L:w.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in r.items()}|dict(release=0))
shared={r['id']:r for r in frozen('mass44.csv','f7d701267dd2862cdb63578dec5b2334816d3d766fad41ef071da9220c32b2df')}
arms={r['part']:r for r in frozen('g43-link-map.csv','f099c5d47b1f47604ffdcc23492d6368215dc24aeaba494b8ecf8af0b0dc552a')}
power=frozen('ee44-duty.csv','bf477caf06d97c0d61b80d5d4b501afad34ab70c73ac3b3013c4a164a7ef59e8')
head={r['id']:r for r in M.read(M.l.read('mass.csv'))}
assert len(head)==715 and len(shared)==1247 and set(head).isdisjoint(shared)
assert set(head)|set(shared)==set(M.original) and set(head)<=set(M.R)
assert not set(M.R)&set(M.N) and set(M.N)==set(M.meta)
assert 'B60_volume'in M.N
levels=['low','mid','high']
comp=[]
def row(k,mod,typ,xyz,grams,note):
    x,y,z=xyz
    return dict(id=k,module=mod,source=typ,x=x,y=y,z=z,ext_x=x,ext_y=y,ext_z=z,
        low_g=grams[0],mid_g=grams[1],high_g=grams[2],notes=note)
def add(k,mod,typ,v,g,factors,note):
    return row(k,mod,typ,v.Center().toTuple(),[g*i for i in factors],note)
for k,v in M.R.items():
    if k in head:
        r=head[k]
        assert max(abs(float(a)-b) for a,b in zip(r['bounds'].split(),M.bb(v)))<.03
        d=add(k,'L21','retained',v,float(r['g']),(1,1,1),'L21 mass.csv, planning mass fixed')
    else:
        r=shared[k]
        assert abs(float(r['mm3'])-v.Volume())<.05
        mod='L21' if r['post_in_L21']=='1' else r['group']
        d=row(k,mod,'retained',tuple(float(r['cad_'+a])for a in 'xyz'),[float(r[x+'_g']) for x in levels],r['line_id'])
        if mod=='L21':d['high_g']=d['low_g']=d['mid_g']
        if mod=='06-arm':
            a=arms[r['cad_id']]
            index=int(a['link'])
            if index>=0:
                x=float(a['local_x_mm']);z=float(a['local_z_mm'])
                d['ext_x']=-12.6+[0,315,620][index]+x
                d['ext_z']=930+z
    comp.append(d)
for k,v in M.N.items():
    r=M.meta[k]
    f=(1,1,1) if k=='B60_volume' else {'al':(.94,1,1.08),'steel':(.85,1,1.05),'petg':(.70,1,1.08),
      'liner':(.5,1,2),'ins':(.7,1,1.3),'TBD':(.5,1,2)}.get(r['material'],(.7,1,1.5))
    d=add(k,'added '+r['lot'],'new',v,r['g'],f,r['material']+' factors '+str(f))
    if k.startswith(('bezel_arm','bezel_bar','trim_forearm')):
        u=complex(d['x']+145.72475,d['z']-644.51305)/complex(math.cos(math.radians(10)),math.sin(math.radians(10)))
        d['ext_x']=302.4+u.real
        d['ext_z']=930+u.imag
    comp.append(d)
assert len(comp)==len(M.R)+len(M.N)
assert sum(r['module']=='06-arm' for r in comp)==130
comp.append(row('L21-lead','L21','allowance',(0,0,950),[63]*3,'L21 motor leads once'))
assert abs(sum(r['mid_g']for r in comp if r['module']=='L21')-7232.54)<.01
write('installed44',comp)
retire=[dict(id=k,group=shared[k]['group'],line_id=shared[k]['line_id'],removed_g=float(shared[k]['mid_g']))for k in shared if k not in M.R]
write('retired44',retire)
grow=[
 ('loom',(0,0,540),(450,900,1650),'12/24/44 cable m at 37.5 g per m. Includes strain relief and USB-02, excludes L21 lead and protected volume'),
 ('receiver',(0,0,375),(518.4,1296,2268),'Al plate equivalent 320 x 300 x 2 / 400 x 300 x 4 / 420 x 400 x 5 mm. Independent foundation TBD'),
 ('keeper hardware',(40,0,350),(120,300,600),'12/30/60 anchors at 10 g. Extra restraints beyond modeled metal only'),
 ('arrest',(-12.6,-265,900),(600,1500,3600),'Three arrest devices at 0.2/0.5/1.2 kg lumped at shoulder. Torque and mounting unverified'),
 ('safety',(0,0,460),(300,750,1500),'Six protection or switch blocks at 50/125/250 g. Excludes modeled E25 and breakout'),
 ('survey',(0,0,420),(250,500,1000),'20 proximity cliff and edge stations with mounts at 12.5/25/50 g. No D455 or C1 duplication'),
 ('host',(0,0,650),(200,400,800),'Four workstation interface and consent assemblies at 50/100/200 g exclusive of USB cable'),
 ('thermal',(0,0,600),(150,450,900),'Three cooling or insulation assemblies at 50/150/300 g. Excludes modeled Pi cooler'),
 ('finish',(200,0,300),(5,15,30),'Paint on 0.1 m2 at 50/150/300 g per m2. Modeled trim accounted separately')]
growth=[row(k,'growth','reserve',xyz,g,n)for k,xyz,g,n in grow]
write('growth44',growth)
def sumset(ls,stat='mid',ext=False):
    m=[r[stat+'_g']/1000 for r in ls]
    kg=sum(m)
    key='ext_'if ext else ''
    a=[sum(g*r[key+t]for r,g in zip(ls,m))/kg if kg else 0 for t in 'xyz']
    return dict(kg=kg,x_mm=a[0],y_mm=a[1],z_mm=a[2],about300_kgm=kg*(a[2]-300)/1000)
mods=sorted({i['module'] for i in comp})
out=[]
for group in mods+['growth','aggregate','upper_only','arm_extended']:
    part=(growth if group=='growth' else [r for r in comp if group=='aggregate' or group==r['module'] or
        group=='upper_only' and r['module']!='02-carriers' or group=='arm_extended' and (r['module']=='06-arm' or r['id'].startswith(('bezel_arm','bezel_bar','trim_forearm')))])
    for lev in levels:
        out.append(dict(group=group,scenario=lev,rows=len(part),**sumset(part,lev,group=='arm_extended')))
write('module44',out)
oem=row('H5M11-R148V','OEM','reference',(0,0,103),[60000]*3,'X and Y assumed centered')
obj=row('object','load','reference',(-12.6,-265,930),[500]*3,'shoulder or extended')
obj['ext_x']=722.4
upper=[r for r in comp if r['module']!='02-carriers']
pack=next(r for r in comp if r['id']=='B60_volume')
L,W,H=[b-a for a,b in zip(M.bb(M.N['B60_volume'])[:3],M.bb(M.N['B60_volume'])[3:])]
def test(part,lev,ext):
    a=sumset(part,lev,ext)
    p=sumset(part+[oem],lev,ext)
    rem=50-a['kg']
    return dict(payload_kg=a['kg'],payload_x=a['x_mm'],payload_y=a['y_mm'],payload_z=a['z_mm'],**p,
        available_kg=rem,z_margin_mm=300-p['z_mm'],base_z_max_mm=300-1000*a['about300_kgm']/60,
        deck_static_N=9.80665*a['kg'],static_Mx_Nm=-.00980665*a['kg']*a['y_mm'],static_My_Nm=.00980665*a['kg']*a['x_mm'],
        mass_and_z_only=int(rem>=0 and p['z_mm']<=300))
roll=[]
for lev,extra,pose in product(levels,(0,1),('parked_empty','shoulder_half','extended_half')):
    ext=pose=='extended_half'
    addlist=(growth if extra else [])+([]if pose=='parked_empty'else [obj])
    for label,part in [('S44_with_02',comp),('S44_without_02',upper),('Hermes_arithmetic',upper)]:
        part=part+addlist
        if label=='Hermes_arithmetic':v=test(part,lev,ext)
        else:v={key:''for key in test(upper,lev,False)}|sumset(part,lev,ext)
        roll.append(dict(reference=label,scenario=lev,growth=extra,pose=pose,**v))
write('load44',roll)
# EE44 data-only comparisons. No fit or orientation inferred.
sizes={'N20':(960,5.3,262,166,79),'N25':(1200,6.8,262,200,82),'N30':(1440,8.1,261,232,81),
       'N40':(1920,11.1,300,171,144),'B60':(2880,12.5,300,175,150)}
pout=[];energy=[]
for k,(wh,kg,l,w,h)in sizes.items():
    for space in ('fixed_centre','raised_10mm'):
        xyz=(pack['x'],pack['y'],pack['z'] if space=='fixed_centre'else 365+10+h/2)
        alt=row(k,'sensitivity','reference',xyz,[kg*1000]*3,'mass replacement only')
        seq=[r for r in upper if r!=pack]+[alt,obj]
        for lev,extra,ext in product(levels,(0,1),(False,True)):
            result=test(seq+(growth if extra else []),lev,ext)
            maxz=xyz[2]-1000*result['about300_kgm']/kg
            pout.append(dict(pack=k,space=space,pack_z=xyz[2],max_z_if_others_fixed=maxz,delta_length=L-l,
                delta_width=W-w,delta_height=H-h,minimum_floor_clearance_mm=xyz[2]-h/2-365,scenario=lev,
                growth=extra,extended=int(ext),**result))
    for p in power:
        for frac in (.65,.75):
            avail=wh*frac*.8
            energy.append(dict(pack=k,case=p['case'],path=p['path'],nominal_Wh=wh,usable_fraction=frac,hold_fraction=.20,
                 dispatch_Wh=avail,EE44_load_Wh=float(p['pack_Wh']),energy_margin_Wh=avail-float(p['pack_Wh']),
                 min_V=float(p['min_V']),minimum_over40=int(float(p['min_V'])>=40),traction_separate_Wh=float(p['traction_Wh'])))
write('pack44',pout);write('energy44',energy)
ins=[Path(p)for p in ['base.py','model.py']]+[Path(sys.argv[1])]+[root/i for i in ['mass44.csv','g43-link-map.csv','ee44-duty.csv','load44.py']]
write('load-inputs44',[dict(name=p.name,sha256=digest(p))for p in ins])
print('Initial, retired, added, net solids',len(M.original),len(retire),len(M.N),len(comp)-1)
for r in roll:
    if r['scenario']=='mid' and r['pose']!='parked_empty'and r['reference']=='Hermes_arithmetic':print(r)
# Forward static gravity in G43 plane. Arms maps exact local instances only.
links={r['id']:int(arms[r['id'].split('-',1)[1]]['link']) for r in comp if r['module']=='06-arm'}
links.update({k:1 for k in M.N if k.startswith(('bezel_arm','bezel_bar','trim_forearm'))})
jout=[]
for lev,payload in product(levels,[0,.25,.5]):
    for j,(joint,ref,xj)in enumerate(zip('SEW',[30,9.6,5],[-12.6,302.4,607.4])):
        mom=sum(r[lev+'_g']*(r['ext_x']-xj)*1e-6 for r in comp if links.get(r['id'],-1)>=j)
        load=9.80665*abs(mom+payload*(722.4-xj)/1000)
        jout.append(dict(scenario=lev,object_kg=payload,joint=joint,axis_x=xj,gravity_Nm=load,screen_Nm=load*1.5,
                         G43_catalog_reference_Nm=ref,residual_Nm=ref-load*1.5))
write('link44',jout)

