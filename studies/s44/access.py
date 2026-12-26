# SPDX-License-Identifier: MIT
"""Nominal OCC insertion, independent visibility and removal checks on the parked change."""
from model import *
rows=[];data=[];body=R|N
def run(label,key,q,obs,skip=()):
    n=len(data);v=hits(q,key,obs,label,data,skip)
    rows.append(dict(case=label,item=key,retained=len(obs),broad_candidates=len(data)-n,blocked=len(v),worst_mm3=max(v.values(),default=0),blockers=' '.join(v),release=0))
    if v:print(label,key,len(v),' '.join(v)[:70],flush=True)
def omit(*terms):return {k:q for k,q in body.items()if not k.startswith(terms)}
for s in (-1,1):
    key='cowl_'+str(s)
    obs=omit('cowl_M4')
    for z in (259,374):
        run('Cowl tool 12 OD',key+str(z),drill(273,s*65,z,12,175),body)
        run('M4 pull nominal',key+str(z),drill(269,s*65,z,7,167),obs)
    for dx in (0.5,4,16,26,66,112,130,208,260):
        run('Cowl +X '+str(dx),key,N[key].translate((dx,0,0)),obs)
    for side in (-1,1):
        run('One half shift '+str(side*.55),key,N[key].translate((0,side*.55,0)),obs)
    for dx in (0,20,90):
        v=N[key].rotate((0,0,303),(1,0,303),.65).translate((dx,0,0))
        run('Roll 0.65 deg X'+str(dx),key,v,obs)
    # True tool diameter and actual approach through clip bore are separate.
for y in (-308,-216,-140):
    run('Tray bit 5 OD','tool'+str(y),drill(345.001,y,445,5,140),body)
for i in (115,223):
    for r in (-1,1):
        run('Forearm bit 5 OD','armTool'+str(i)+str(r),localarm(c(i,-370,21.4*r,5,129.798,(0,1,0))),body)
for dx in (1,6,20,90):
    run('Slide fascia '+str(dx),'trim_tray',N['trim_tray'].translate((dx,0,0)),omit('bezel_M3_'))
for dy in (-.5,-4,-14,-28,-80,-130):
    run('Pull cap '+str(dy),'trim_forearm',N['trim_forearm'].translate((0,dy,0)),omit('bezel_arm_','bezel_bar_'))
for dz in (-.5,-7,-18):
    run('Transit only +X cover gap '+str(dz),'swept',b(221,-108,403+dz,590,108,404),{k:v for k,v in R.items()})
# Irrespective of upper alignment, an OEM deck is incompatible with this low receiver.
for h in (357,365):run('Deck keepout','OEM'+str(h),b(-232.5,-272.5,0,232.5,272.5,h),N)
# Chamber before any bars. Nut overlap scoped to old vs new aperture.
for u in [-1,1]:
    for x in [-62,62]:
        run('Rib vertical service before rest of frame',f'{u}_{x}',c(x,u*60,238.21,9.5,150),{k:v for k,v in body.items()if G.get(k)in ['01-frame','03-battery'] or meta.get(k,{}).get('lot')=='guide'})
for k,q in N.items():
    if k.startswith('stay_'):
        side=1 if 'L'in k else -1
        run('Before body panels and pack',k,drill((72 if side==1 else 82)+9.6,125*side,float(k[-3:]),10,180),{n:v for n,v in body.items()if G.get(n)in ('01-frame','03-battery')or n.startswith(('stay_','runner_'))})
outcsv('access',rows);outcsv('access-pairs',data)
print(len(rows),len(data),sum(r['blocked']>0 for r in rows))

