# SPDX-License-Identifier: MIT
"""Rebuild EE73 dispatch and exchange timing directly from duty vectors.
Different fixed tasks per floor are scenarios, not surveyed building times."""
from pathlib import Path
import csv,sys,math
from collections import defaultdict,Counter
folder=Path(sys.argv[1])
def read(name):
    with (folder/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def close(a,b):
    assert abs(float(a)-float(b))<2e-5,(a,b)
baseWh=(1355.4-(29.281-26)*39.5)*.8*.8
cap={e:baseWh*t for e,t in zip(['warm','mild','cold'],[1,.85,.65])}
loads=defaultdict(list)
for r in read('load'):
    if r['route']=='survey':loads[r['id']].append(r)
compulsory={'start','localize','retreat','isolate'}
last={'review','authorized export'}
delay={'hold','extra contact','yield','detour','moving revisit'}
crossing={'car approach','car path','car sill','ride and wait','button'}
def duty(n,sizes,wait,which):
    result=[]
    baseline=loads[n]
    path=next(r for r in baseline if r['stage']=='interroom')
    for i,count in enumerate(sizes):
        def portion(r):
            t=r['stage']
            if t in compulsory:return 1
            if t in delay:return int(i==wait)
            if t in last:return int(i==len(sizes)-1)
            if t in crossing:
                rooms=range(sum(sizes[:i])+1,sum(sizes[:i+1])+1)
                return sum(k in rooms for k in ([8,16] if which=='previous' else [9,17]))/2
            return count/24
        v=[(r,float(r['s'])*portion(r)) for r in baseline]+[(path,360*((i>0)+(i+1<len(sizes))))]
        result.append((sum(s for r,s in v)/60,*[1.05*sum(s*float(r[k]) for r,s in v)/3600 for k in ['D','U']]))
    return result

def key(a):return a['id'],a['env'],a['rooms'],a['wait_on'],a['elevator']
runs={};counts=Counter()
for r in read('dispatch'):
    parts=list(map(int,r['rooms'].split('+')))
    assert sum(parts)==24
    t=duty(r['id'],parts,int(r['wait_on'])-1,r['elevator'])
    runs[key(r)]=[x[0] for x in t]
    margin=[cap[r['env']]-max(x[i] for x in t) for i in [1,2]]
    close(margin[0],r['minD']);close(margin[1],r['minU'])
    assert (min(margin)>=0)==bool(int(r['energy_only']))
    if (r['id'],r['env'])==('audit','mild'):
        counts[r['rooms'],1]+=int(r['energy_only']);counts[r['rooms'],0]+=1
print('Independent dispatch',len(runs),'matched.')
for state in dict.fromkeys(k[0] for k in counts):
    print('%s mild audit %d/%d energy-only.'%(state,counts[state,1],counts[state,0]))
def timing(t,n,cycle,serial=False):
    # Published queue permits installation as soon as the next pair finishes.
    # Serial bound assumes pair must be available before the whole exchange starts.
    q=[0]*n
    station=elapsed=0
    for i,work in enumerate(t):
        if i:
            elapsed=max(elapsed,q[i%n])+25 if serial else max(elapsed+25,q[i%n])
        elapsed+=work
        station=max(station,elapsed+25+30)+cycle
        q[i%n]=station
    return elapsed
times=defaultdict(list)
queue=read('attended')
for r in queue:
    t=runs[key(r)]
    n=int(r['sets']);cycle=int(r['cycle_minutes'])
    assert int(r['packs'])==2*n
    close(r['additional_bundle_USD'],1299.98*(n-1))
    a=timing(t,n,cycle);b=timing(t,n,cycle,True)
    close(sum(t),r['operating_min']);close(a,r['total_min'])
    if r['id']=='audit':times[n].append((a,b))
print(len(queue),'assisted schedules matched. Best elapsed minutes by pair count, audit only.')
for n,v in sorted(times.items()):
    print('%d sets. Published %.2f, full exchange after ready %.2f, max delay increase %.2f.'%(n,min(x for x,y in v),min(y for x,y in v),max(y-x for x,y in v)))
print('Even precharged pairs require supervision, cooldown, positive withdrawal support and renewed site localization. No autonomous recharge claim.')
