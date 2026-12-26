# SPDX-License-Identifier: MIT
"""One release register for S49F. All hypotheses and requirements are intentionally held."""
from measure import *
import itertools
newset={k for k in O if k not in old}
retired=old.keys()-O.keys()
origin={r['id']:list(map(float,[r[k]for k in 'x0 y0 z0 x1 y1 z1'.split()]))for r in csvin(out/'body.csv')}
late={r['id']:list(map(float,r['box'].split())) for r in csvin(p/'head/fixed-weight.csv')}
origin.update(late)
sups=csvin(out/'support.csv');rows=[]
for v in sups:
 assert v['limiting']not in retired
 deg=float(v['deg']);sn=float(v['sign']);rx=math.sin(math.radians(deg))*sn;ry=math.cos(math.radians(deg))*sn
 top,k=max((rx*origin[k][3 if rx>0 else 0]+ry*origin[k][4 if ry>0 else 1],k)for k in newset)
 rows.append([deg,sn,v['limiting'],float(v['origin']),k,top,float(v['origin'])-top,0])
assert min(r[-2]for r in rows)>0
wr('same-route','deg dir support origin closest_change change_bound inside_mm release',rows)
gate=[]
def item(name,where,v,units,margin,comment,source):
 gate.append(['S49F',name,where,v,units,margin,comment,source,0])
item('inspection mass','parked plus test object',V[0],'kg',110-V[0],'110 kg internal comparison only','out/mass.csv')
for m in sets:item('handling',m[0],m[1],'kg','TBD',m[5],'out/handling.csv')
for v in csvin(out/'route.csv'):
 if v['yaw']=='5'and v['opening']=='812.8':
  for h in ['zero_floor','biased_floor']:item('rectangular opening','intrusion '+v['intrusion']+' mm '+h,5,'deg',v[h],'per side mm after allowance. No leaf sweep','out/route.csv')
for a in csvin('in/ee/profile.csv'):
 if a['env']!='service'or a['mode']!='stress'or a['n']!='1'or a['case']not in ('shared','EE50'):continue
 if a['route'] in ('mixed3','mixed4'):
  for s in ['U','D']:
   v=float(a['worst'+s+'A'])
   item('split energy',a['case']+' '+s+' '+a['route'],v,'Ah',15.6-v,'conditional demand comparison. No pooling, no power','in/ee/profile.csv')
 if a['route']=='survey':
  for s in ['U','D']:item('requested survey',a['case']+' '+s,a[s+'_Wh'],'Wh','FAIL','three floors 24 rooms. Unpowered here','in/ee/profile.csv')
for task,status,ref in [('apron and termination','wiring still unmated and unbounded','out/recheck-motion.csv'),('power','interrupts, thermal and fault stop unresolved','in/ee/protection.csv'),('long arm','arm restraint absent. Separate 20.31 mm parked sleeve gap only','in/signoff.csv'),('arrest','fixed seat does not rotate. Secondary restraint unresolved','in/head/fixed-fit.csv'),('opening','unlocking, manual controls, fire and egress functions excluded. No door, button or host use','in/signoff.csv'),('wheel support','wheel and tie failures remain','frame/README.md'),('mock service','positive catcher, dual foundations, anti-runback, harness custody unqualified','out/rests.csv')]:
 item(task,'all','HOLD','gate','TBD',status,ref)
wr('signoff','revision topic condition challenge unit margin note evidence release',gate)
mats=csvin('in/head/mass.csv')
active=next(moment(r)for r in mats if r['model']=='locked'and r['basis']=='head')-next(moment(r)for r in mats if r['model']=='inert'and r['basis']=='head')
xrows=[]
for arch in ['shared','split']:
 adds=[v for v in csvin('in/ee/changes.csv')if v['option']==arch]
 for yaw,delta in [('stationary',0),('yaw comparison',active)]:
  for unit in [4,5,5.5,6]:
   x=V+gx+sum(moment(v)for v in adds[1:])+delta+vec(4*(unit-5),-13,0,70)
   xrows.append([arch,yaw,unit,*at(x),110-x[0],unit+(110-x[0])/4,0])
wr('combined','electrical head module_kg kg approx_x approx_y approx_z remaining maximum_module_kg release',xrows)
# Scope bought, machined and removed. No summing scenarios. 
rr=[]
def lot(n,thing,route,src,rule,ks):
 assert ks
 for k in sorted(ks):
  assert k in O
  rr.append([n,thing,k,route,src,rule,'TBD',0])
for j,tag in [('rail49','4 individually oriented captive guide blocks'),('dog49','two keyed integral abutments'),('tray49','352 x 192 x 4 blank, windowed'),('B49_lid','451 x developed 5052-H32 1.5 offset cover')]:
 lot(j,tag,'form' if j=='B49_lid'else'machine','INDEX.md','replace old interface only',[k for k in O if k.startswith(j)])

for j,name,sku in [('tie49_', 'M5 x 12 ISO4762','386791-SSCF-M5-12-12-9-Z'),('link49_','M4 x 12 ISO4762','386776-SSCF-M4-12-12-9-Z'),('lock49_','M4 x 25 ISO4762','386780-SSC-M4-25-12-9-Z'),('B49_M4_', 'M4 x 8 ISO7380-1','494850-SSB-M4-8-10-9-Z')]:
 lot(j,name,'buy comparison','https://www.accu.co.uk/'+('socket-button-screws/'if j=='B49_M4_'else'metric-cap-head-screws/')+sku,'compare actual tip, underhead and drive limits', [k for k in newset if k.startswith(j)])
for t,g in itertools.groupby(sorted(late),lambda k:k.split('_')[0]):
 lot('H49-'+t,t+' L28 parked only','seat study','in/head/fixed-weight.csv','not incremental to any moving neck',list(g))
assert set(r[2]for r in rr)==newset and len(rr)==72
wr('order-delta','lot description id disposition reference limit price release',rr)
print('ok',len(gate),'checks',len(newset),'added',len(retired),'retired')

