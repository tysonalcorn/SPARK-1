# SPDX-License-Identifier: MIT
"""Exhaustive S49F occurrence and allowance accounting. Inert, no physical validation."""
from basis import *
from drawer import slidekeys
from collections import defaultdict
import numpy as np
P={r['id']:r for r in csvin(p/'provisions.csv')}
def family(k,r):
    a=r['group']
    if k in P:
        if a=='wheel stations':return 'Wheel drive allowances'
        if a=='challenge':return 'External load'
        if k=='floor balance':return 'Unallocated floor'
        if k.startswith('L24-'):return 'Head and local provisions'
        if a=='growth':return 'Body growth'
        if a=='G44':return 'Arm incl loom and catch provision'
        if a=='USB':return 'Tray and USB'
        return 'Electrical and wheel safety provisions'
    if a in ('L24','L27 stationary','L28 seat'):return 'Head and local provisions'
    if a in ('Shoulder 90','G44','S46 jaws'):return 'Arm incl loom and catch provision'
    if a in ('05-tray','USB','S46 tray and cable','keel'):return 'Tray and USB'
    if a in ('01-frame','03-battery'):return 'Structural frame'
    if a in ('G46 backing','G48 roller','Pod and mounts'):return 'Wheel supports and rollers'
    if a in ('08-shell','S46 pods','added finish','Front enclosure','G48 cover','S48 cover','S48 return'):return 'Skin and attachments'
    if a=='04-systems':return 'Electronic loads and mounts'
    if a.startswith('EE') or a=='S48 rack' or k in ('D_AM','D_DC24','D_AMends','D_DC24ends'):return 'Regulation and controller hardware'
    if k in ('pack_in_foam','U_foam'):return 'Two B30 battery references'
    if a in ('G48 fixed','G48 roller','G48 primary','G48 backup','G48 car','D49 stops'):return 'Battery carriers and structure'
    raise ValueError(k)

def vec(m,x,y,z):return np.array([1.,float(x),float(y),float(z)])*float(m)
def moment(r):return vec(*(r[k]for k in ('kg','x','y','z')))
def at(q):return [q[0],*(q[1:]/q[0])]
def total(d):return sum(moment(i)for i in d.values())
money=[]
def md(name,x):money.append([name,*at(x),110-x[0],5+(110-x[0])/4,0])
O={r['id']:r for r in csvin('account/adjusted.csv')}
old={r['id']:r for r in csvin(p/'ledger.csv')}
base=total(old)+total(P)
md('S48 original',base)
assert abs(base[0]-105.621903)<1e-5
for k in ['Lbackup_HTH','Rbackup_HTH']:O[k]['kg']=.643;O[k]['method']='HTH source sensitivity'
adj=total(O)+total(P)
md('S48 corrected with HTH',adj)
chg={r['id']:r for r in csvin(out/'changed.csv')}
repl=csvin(out/'replace.csv')
r=[]
for k in repl:
 j=k['id'];z=k['action']=='new';g='G48 fixed'if j.startswith(('U_','B49'))else 'S48 rack'
 t=chg[j]if z else O[j];delta=float(t['kg'])*(1 if z else -1)
 if z:O[j]=dict(t,group=g,method='solid volume allowance',source='S49F density gauge')
 else:del O[j]
 r.append([j,k['action'],g,delta,0])
wr('edits','id action group delta_kg release',r)
A=csvin(out/'body.csv');assert set(O)=={r['id']for r in A}
md('S49 intermediate controller and folded lid only',total(O)+total(P))
for r0 in csvin(p/'head/delta.csv'):
 if r0['action']=='remove':
  o=O.pop(r0['part']);r.append([r0['part'],'retired','seat',-float(o['kg']),0])
for row in csvin(p/'head/fixed-weight.csv'):
 k=row['id'];assert k not in O
 O[k]=dict(row,kg=float(row['g'])/1000,group='L28 seat',source='L28-F',method=row['basis'])
 r.append([k,'new','seat',float(row['g'])/1000,0])
wr('edits','id action group delta_kg release',r)
assert len(O)==2208
A=list(O.values())
V=total(O)+total(P)
md('S49F retained allowances',V)
wt=defaultdict(list); parts=[]
for j in [r['id']for r in A]+list(P):
 q=(O|P)[j];g=family(j,q);wt[g].append(q)
 parts.append([j,g,j in P,q['group'],q['method'],q['source'],q['kg'],q['x'],q['y'],q['z'],0])
wr('ledger','id family off_model group method source kg x y z release',parts)
rows=[];sm=0
for g,x in sorted(wt.items(),key=lambda qq:-sum(float(t['kg'])for t in qq[1])):
 m=sum(moment(y)for y in x);sm+=m[0]
 rows.append([g,len(x),*at(m),sum(float(y['kg'])for y in x if y['id']in P),100*sm/V[0],0])
wr('pareto','family n kg x y z off_model_kg cumulative_pct release',rows)
assert abs(sm-V[0])<1e-7
H,L,F,C=slidekeys(O)
dock=sum(moment(O[k])for k in sorted(C))
add=vec(2.1,226,0,313)
groups={'front drawer':C,'shield and 4 screws':F,'fixed cleats and two locks':H|L,'head budgeted hardware':{k for k in O if O[k]['group'] in ('L24','L27 stationary','L28 seat')},'arm gauge':{k for k in O if family(k,O[k]).startswith('Arm')},'tray and cable':{k for k in O if family(k,O[k])=='Tray and USB'}}
for k in range(4):groups[f'detached cold station {k}']={i for i in C if i.startswith(('cold'+str(k),'S48_face_'+str(k)+'_','iGVD'+str(k)))}
sets=[[g,*at(sum(moment(O[k])for k in v)),'installed scope only',0] for g,v in groups.items()]
sets.append(['front plus safety provision',*at(dock+add),'move entire 2.10 kg pool to protected volume, no double count',0])
for u in csvin('account/handled.csv'):
 sets.append([u['side']+' battery plus transfer bar',u['transfer_kg'],'','','','independent receiver required',0])
wr('handling','scope kg x y z boundaries release',sets)
wr('handled-ids','scope id release',[[g,k,0]for g,v in groups.items()for k in sorted(v)])
sd=vec(1.94,0,0,500);yaw=vec(1.19,0,0,516);tep=vec(.287,179.5,-269.5,356.5)
md('S49F broad SD and separate legacy yaw',V+sd+yaw)
r=sum(vec(a['kg'],a['x_mm'],a['y_mm'],a['z_mm'])for a in csvin('relay/delta.csv'))
md('S49F upper alternative only',V+r)
S=csvin('panels/current.csv')
dp=sum(vec(a['net_minus_ledger_kg'],a['x'],a['y'],a['z'])for a in S)
md('S49F print sensitivity only',V+dp)
md('S49F upper plus print sensitivity',V+r+dp)
# G49 starting from signed S48 supplement. Rebase signed old terms, including EE bracket mismatch. 
G=csvin(p/'mech/overlay_ledger.csv')
dels={r['id']for r in csvin(p/'mech/overlay_remove.csv')}
gx=sum(np.array([float(row[k])for k in ['delta','mx','my','mz']])for row in G[1:7])
gm={t['id']:t for t in csvin(out/'mechanical-sensitivity.csv')}
# S48 removed floor/sled mass charged by supplement. Restore original booked mass before subtraction.
for k in ['D_sled','U_sled','D_floor','U_floor']:gx+=moment(old[k])-moment(O[k])
# Bracket delta is 0.19133154 minus actual 0.11731744. Preserve aggregate conservative moment at bracket zone.
gx+=vec(.11818683-.11731744,169.49,217.98,280.43)
gx[3]+=50 # move four assumed modules from z67.5 to z70
for k,y in gm.items():
 if '_strap' in k:
  gx+=vec(float(y['mm3'])*2.7e-6,y['x'],y['y'],y['z'])-moment(O[k])
# Non-floor cable/connector & pack moments retained. This is a sensitivity, not an exact balanced CG.
md('F/X G49 overlay before external regulation',V+gx)
md('F/X with local TEP provision',V+gx+tep)
md('F/X broad alternative power instead',V+gx+sd+yaw)
md('F/X broad plus upper pair and print sensitivity',V+gx+sd+yaw+r+dp)
md('F/X broad plus web allowance',V+gx+sd+yaw+np.array([float(G[9][k])for k in ['delta','mx','my','mz']]))
wr('mass','branch kg x y z remaining_to110 max_per_wheel_at110 release',money)
print(*[x[:2]for x in money],sep='\n')
print('sets',sets[:6])

