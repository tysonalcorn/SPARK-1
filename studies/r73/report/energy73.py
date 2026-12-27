# SPDX-License-Identifier: MIT
"""Integrate recorded phases by rail and find first budget exhaustion, EE73 tables."""
import csv,sys,math
from pathlib import Path
from collections import defaultdict
def read(name):
    with (Path(sys.argv[1])/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def close(x,y):assert abs(float(x)-float(y))<2e-5,(x,y)
hours=defaultdict(list)
loads=read('load')
for x in loads:
    keys=list(x)
    for k in 'DU':close(x[k],sum(float(x[n]) for n in keys[keys.index('Dlogic'):] if n.startswith(k)))
    hours[x['id'],x['route']].append((float(x['s']),float(x['D']),float(x['U']),x['stage']))
def use(seq,i):return math.fsum(r[0]*r[i] for r in seq)/3600
def bound(seq,maxWh):
    best=(sum(r[0] for r in seq)/60,'end','end')
    for i in [1,2]:
        elapsed=0;rem=maxWh*3600/1.05
        for row in seq:
            spend=row[0]*row[i]
            if spend>rem:
                best=min(best,((elapsed+rem/row[i])/60,'DU'[i-1],row[3]))
                break
            elapsed+=row[0];rem-=spend
    return best
base=(1355.4-3.281*39.5)*.8*.8
summary=read('energy')
res={}
for x in summary:
    tag=x['id'],x['route'],x['env']
    cap=base*dict(warm=1,mild=.85,cold=.65,oldCold=.65*.7/.8)[x['env']]
    close(cap,x['each'])
    if tag[0]=='B44':continue # earlier branch, no device-level rows
    seq=hours[tag[:2]]
    assert seq
    close(sum(a[0] for a in seq),float(x['minutes'])*60)
    dw,uw=[use(seq,i) for i in [1,2]]
    close(dw,x['DWh']);close(uw,x['UWh'])
    d,u=cap-1.05*dw,cap-1.05*uw
    close(d,x['Dnet']);close(u,x['Unet'])
    z,j,t=bound(seq,cap)
    close(z,x['first']);assert (j,t)==(x['bound'],x['phase'])
    res[tag]=d,u,z
assert len(res)==156
print('858 phases, 156 mode/route/environment budgets, each independent rail with 5% extra demand.')
for n,r,e in [('audit','mixed3','warm'),('audit','mixed3','mild'),('retained','mixed3','mild'),('audit','mixed3','cold'),('low','mixed3','mild'),('audit','mixed4','mild'),('audit','survey','mild'),('low','survey','mild')]:
    print('%s %s %s. Drive and upper margins %+.2f/%+.2f Wh, first limit or end %.2f min.'%((n,r,e)+res[n,r,e]))
print('Mean traction cut needed, mild 3 h %.2f W, cold %.2f W.'%tuple(-res['audit','mixed3',e][0]/(3*1.05) for e in ['mild','cold']))
# Same integrated Wh, grouped phases vs apportioned room visits. Keep start/end and
# two lift journeys. Delay bundle after room 1 or room 24 is deliberately bracketed.
s=hours['audit','survey']
assert len(s)==30
for j in [1,24]:
    alt=s[:3]
    for room in range(1,25):
        seq=[(*[a[0]/24],*a[1:]) for a in s[3:13]+[s[20]]]
        alt+=seq
        if room in [8,16]:alt.extend((a[0]/2,*a[1:]) for a in s[13:19])
        if room==j:alt+=[s[19]]+s[21:26]
    alt+=s[26:]
    for i in [1,2]:close(use(s,i),use(alt,i))
    m,k,stage=bound(alt,base*.85)
    print('Same survey energy, room-wise allocation, delays after room %d. First limit %.2f min on %s during %s.'%(j,m,k,stage))
print('Phase order only. No duty, pulse, energy transfer, evacuation or room completion credit.')
