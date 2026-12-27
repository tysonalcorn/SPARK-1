# SPDX-License-Identifier: MIT
"""Integrate time-weighted stages separately and locate first supply reserve."""
from pathlib import Path
from collections import defaultdict
import csv,sys
def read(n):
    with (Path(sys.argv[1])/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def close(a,b):assert abs(a-float(b))<.00002,(a,b)
def key(r):return r['design'],r['route'],r['key']
g=defaultdict(list)
for p in read('phases'):g[key(p)].append(p)
n=0
for r in read('dispatch'):
    a=sorted(g[key(r)],key=lambda x:int(x['idx']))
    cap={'room':784.51232,'mild':666.835472,'cold':509.933008}[r['environment']]
    close(cap,r['cap'])
    t=min(float(r['minutes']),1e9)
    dt=sum(float(x['t']) for x in a)
    close(dt/60,t)
    for bus in ('U','D'):
        used=elapsed=0.
        for x in a:
            demand=float(x[bus])*float(r['multiplier'])
            sec=float(x['t'])
            step=demand*sec/3600
            if used<cap<=used+step:t=min(t,(elapsed+3600*(cap-used)/demand)/60)
            used+=step
            elapsed+=sec
        close(used,r[bus]);close(cap-used,r[bus+'left'])
    close(t,r['first_min'])
    n+=1
    if r['design']=='B44' and r['key']=='target' and r['environment']in ('mild','cold') and r['multiplier']=='1':
        print(r['route'],r['environment'],'demand U/D and margins Wh, first reserve or end min',*[round(float(r[n]),2)for n in ('U','D','Uleft','Dleft')],round(t,2))
        if r['route']=='mixed3' and r['environment']=='mild':
            print('Per-drive upstream W to remove if equal; total +5 percent reduction needed in W at unchanged capacity',round(-float(r['Dleft'])/12,3),round((float(r['D'])*1.05-cap)/3,3))
            print('EMP illustration 705.024 Wh margin',round(705.024-float(r['D']),3))
        if r['route']=='survey' and r['environment']=='mild':
            print('Three full dispatches before return/switch overhead leave Wh',*[round(3*cap-float(r[b]),2)for b in ('U','D')])
print(n,'separate-supply accounting cases checked. No operating credit.')

