"""L26. Change from parked S47 once. Kinematic envelopes have no proof credit."""
from pathlib import Path
import csv, math, numpy as np, itertools
def rows(k):return list(csv.DictReader(open(k+'.csv')))
def save(k,t):
 with open(k+'.csv','w')as f:
    w=csv.DictWriter(f,list(t[0])+['release'],lineterminator='\n');w.writeheader()
    for a in t:w.writerow(a|dict(release=0))
def out(t,v):return dict(case=t,kg=v[0],x=v[1]/v[0],y=v[2]/v[0],z=v[3]/v[0])
def vec(k,q):return float(k)*np.array([1]+[float(q[a]) for a in 'xyz'])
base={r['id']:r for r in rows('base-mass')}
pri={r['id']:r for r in rows('panel-mass')}
o={r['id']:r for r in rows('S47-occurrences')}
items=[]
def row(g,k,i,kg,q,fn):
 items.append(dict(group=g,operation=k,id=i,delta_kg=kg,x=q['x'],y=q['y'],z=q['z'],source=fn));return vec(kg,q)
p=0;s=0;a=0
for r in rows('S47-delta'):
 if r['group']=='trial'and r['action']=='remove':
    n=r['id'];assert abs(float(r['kg_delta'])+float(o[n]['kg']))<1e-7
    s=s+row('rejected_cartridge','remove',n,float(r['kg_delta']),o[n],'S47')
for n,r in base.items():
 if n in pri:
    p=p+row('stationary','remove',n,-.001*float(pri[n]['g']),pri[n],'S47')
    p=p+row('stationary','install',n,.001*float(r['g']),r,'base')
 else:s=s+row('rejected_cartridge','install',n,.001*float(r['g']),r,'base')
a=row('rejected_link','remove','drilled_plate',-.001*float(base['drilled_plate']['g']),base['drilled_plate'],'base')
for r in rows('link-mass'):
 k=r['part']
 if k=='QS4_Body':items.append(dict(group='rejected_link',operation='provisional',id=k,delta_kg='within ring reserve TBD',x=r['x'],y=r['y'],z=r['z'],source='link'));continue
 a=a+row('rejected_link','install',k,.001*float(r['g']),r,'link')
save('S48-delta',sorted(items,key=lambda t:['stationary','rejected_cartridge','rejected_link'].index(t['group'])))
table=sum(float(r['grams'])for r in rows('L24-table-mass')if not(r['id'].startswith('J24_door') or r['id'].startswith('J24_M4_')and r['id'][-1]in'23'))*.001+.001*sum(float(r['g'])for r in pri.values()if r['fixture']=='0')+p[0]
print('table',table,'parts',len(items))
res=sum(vec(r['mid_kg'],dict(x=0,y=0,z=r['z']))for r in rows('L23-allowance')if r['group']!='drive_protection')
root=next(r for r in rows('L25-totals')if r['label']=='head geometric incl shared L25 panel')
roots={'head':vec(root['kg'],root)}
roots.update({r['width']:vec(r['kg'],r)for r in rows('mass-loaded')if r['case']=='park'})
t=[out('bushings',p),out('cartridge',s),out('link',a)]
for n,q in roots.items():
 for f,c in [('L25',q),('sleeve_only',q+p),('rejected_no_link',q+p+s),('rejected_inc_link_no_body',q+p+s+a),('rejected_with_unmapped_reserves',q+p+s+a+res)]:t.append(out(n+'_'+f,c))
save('mass',t)
high=4.479+.001*sum(float(r['g'])for r in base.values()if r['rotation']=='head')-float(o['crown']['kg'])
assert high<5.39
b=[]
for k,m,e in [('legacy_moving_min',3.242327,.020955),('previous_allocation',4.479,.05*math.sqrt(2)),('add_all_rotating_except_replaced_crown',high,.05*math.sqrt(2)),('same_with_350g_installation',high+.35,.05*math.sqrt(2))]:
 for amp in (0,1,1.25,1.75,2):
    meshN=4000/.009/1000/math.cos(math.pi/9)*amp
    fr=m*9.81*4.5*math.sqrt(2);fa=m*9.81*5.5
    torque=fr*e
    moment=fr*(1.13-.962+.0239)+fa*e+meshN*(.0097+.0239)
    p0=fr+meshN+2*moment/.060+.44*fa
    b.append(dict(challenge=k,mass=m,shock=amp,radial_head=fr,mesh_N=meshN,axial=fa,torque=torque,margin_80pct=25.92-torque,moment=moment,moment_margin=124-moment,P0=p0,fs=16300/p0))
save('bearing',b)
print(high)
