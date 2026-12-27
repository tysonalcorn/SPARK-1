# SPDX-License-Identifier: MIT
"""Reconcile identities, masses and source boundaries. No mixing of alternative assemblies."""
from pathlib import Path
import sys,csv
from collections import Counter
G,E,S,L=map(Path,sys.argv[1:])
def t(d,n):
 with (d/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def pick(a,**keys):
 row,=[r for r in a if all(r[k]==v for k,v in keys.items())];return row
def close(x,y):
 assert abs(float(x)-float(y))<1e-5,(x,y)
ledger=t(G,'ledger')
installed={r['id']:r for r in t(G,'four')}
assert len(ledger)==104 and len(installed)==100
assert set(installed)=={r['id']for r in ledger if r['lot']!='retire'}
for r in t(G,'BOM_delta'):
 lot=[x for x in ledger if x['lot']==r['lot']]
 close(sum(float(x['kg'])for x in lot),r['kg_T4'])
 assert len(lot)==int(r['n_T4'])
station=sum(float(x['kg'])for x in ledger)
v=t(G,'head')[0]
assert [int(v[i])for i in ('removed_present','removed_total','add_present','added_total')]==[101,101,0,53]
direct=float(v['delta_kg'])
# S62 independently books the parked L43 change alongside its devices.
q=pick(t(S,'EEparts'),baseline='CK',cancel_retire='0')
close(q['L43park'],direct)
base=126.84626946 # G64 park as in R66 mass64.csv
em=pick(t(E,'mass'),key='guard',mode='plan')
bus=base+float(q['bus'])
close(float(em['kg']),bus+sum(float(q[k])for k in ('L43devices','ctrl','tentative_retire','keeper','bracket','challenge')))
close(q['L43devices'],em['head_delta'])
print('EE66 guard with L42 park and L43 device allowances %.6f, L43 parked debit %.6f'%(float(em['kg']),direct))
for case,n in [('T0',0),('T2F',2),('T4',4)]:
 m=pick(t(G,'mass'),case=case,cfg='guard',pose='park')
 P=float(em['kg'])+n*station/4
 close(P,m['kg']);close(bus,m['from64'])
 close(P+direct,pick(t(G,'index'),pack='guard',variant=case,relay='G9KB')['conditional_L43'])
 print('%s EE66 reference %.3f. With direct L43 base %.3f. No new safety-package credit.'%(case,P,P+direct))
for plana in ('UK','UR','CK','CR'):
 r=pick(t(S,'mass'),pose='park',plan=plana)
 close(float(r['kg']),float(r['start_kg'])+float(r['delta_kg']))
 close(float(r['delta_kg']),sum(float(i['kg'])for i in t(S,'ledger')if i['plan']==plana))
 print(plana,'park %.3f kg with L42'%(float(r['kg'])))
for r in t(S,'EEparts'):
 m=sum(float(r[k])for k in ('base','bus','L43park','L43devices','ctrl','tentative_retire','keeper','bracket','challenge','cancel_retire'))
 close(m,r['kg'])
 j=pick(t(S,'EEguard'),baseline=r['baseline'],no_relay_credit_kg=r['cancel_retire'],route='mixed3',profile='curve')
 # Establish effect of moving the inherited floor versus applying a total-mass multiplier to all loads.
 d=0
 for x in t(E,'stages'):
  if (x['route'],x['key'],x['mode'])!=('mixed3','guard','plan'):continue
  scale=m/float(x['kg']); tq=float(x['Nm']);mv=int(x['move'])
  if 0<tq<5:tq*=scale
  contour=9.6+4*(tq+1.5*.39*((tq/2.36)**2+4*mv))
  floor=9.6+(float(x['required_floor'])-9.6)*scale
  d+=(max(contour,floor)+float(x['D'])-float(x['mot_W']))*float(x['s'])/3600
 close(j['D_Wh'],d)
 print(r['baseline'],'%.3f kg, 3h drive %.3f Wh, margin %+.3f Wh'%(m,d,666.835472-d))
# Substitute parked L44 once or compare entire hub scenario. No fit claim on G65.
delta=t(L,'delta44'); head=t(L,'head44')
net=sum(float(r['kg'])for r in delta if r['group']=='park')
for h in head:
 change=net+(0 if h['mode']=='park'else sum(float(r['kg'])for r in delta if r['group']=='hub'))
 close(h['delta'],change)
 close(h['total'],change+float(h['unplaced_kg'])+float(h['prior_kg']))
 print('L44 %s kit %.3f kg. Arithmetic vs L42 %+.3f kg'%(h['mode'],float(h['total']),float(h['total'])-float(h['prior_kg'])))
for r in t(L,'cost44'):
 close(float(r['reference']),sum(float(r[k])for k in ('support','yaw','head','audio')))
 assert abs(sum(float(r[k])for k in ('reference','material','freight','tax','paid'))-float(r['partial_assembled']))<.011
 if r['case']=='planning':
  print('L44',r['option'],'partial planning USD',r['partial_assembled'],'shop hours',r['paid_h'],'open',r['unknown'])

