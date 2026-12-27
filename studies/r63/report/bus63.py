# SPDX-License-Identifier: MIT
"""EE62 RS03 comparison. Independent voltage root, mission and route reconstruction."""
from pathlib import Path
from collections import defaultdict
from math import sqrt,fsum,isclose
import csv,sys
p=Path(sys.argv[1])
def table(file):
    with (p/(file+'.csv')).open(encoding='utf-8-sig')as fp:return list(csv.DictReader(fp))
def close(x,y):assert isclose(x,float(y),rel_tol=2.e-7,abs_tol=2.e-5),(x,y)
def key(r):return r['route'],r['case'],float(r['kg'])
groups=defaultdict(list)
for r in table('RS_phase'):
    groups[key(r)].append((int(r['index']),float(r['s']),float(r['upper']),float(r['traction'])))
for g in groups.values():
    g.sort()
    assert [r[0]for r in g]==list(range(len(g)))
caps={'new':1152.,'aged':921.6,'aged0':783.36,'cell46':763.776,'cold':584.064}
M=table('RS_energy')
typ={}
for r in M:
    cap=caps[r['state']]
    a=groups[key(r)]
    close(cap,r['each'])
    energies=[fsum(row[1]*row[k]/3600 for row in a)for k in [2,3]]
    for k,v in zip(['U','D'],energies):close(v,r[k])
    def duration(k):
        total=0
        left=cap*3600
        for row in a:
            total+=min(row[1],left/row[k])
            left=max(0,left-row[1]*row[k])
        return total/60
    close(min(duration(2),duration(3)),r['elapsed'])
    if key(r)[2]==130 and r['state']=='aged0':typ[key(r)[:2]]=energies
print(len(groups),'profiles checked over',len(M),'pack cases')
for case in ('stock','metered','hold','road','cold','pcb'):
    print(case,'130 kg, separate pairs, 3h / 4h / 24-room, utility:traction Wh',' '.join('%.2f:%.2f'%tuple(typ[k,case])for k in ('mixed3','mixed4','survey')))
# Reconstruct minimum time via reverse suffix costs. One delay may land on any leg.
def itinerary(case,energy,per_leg_delay=False):
    seq=groups['survey',case,130]
    def unit(i):
        _,dt,a,b=seq[i]
        return dt/60,dt*a/3600,dt*b/3600
    v=[unit(i)for i in range(30)]
    def share(indices,mul):return [mul*fsum(v[i][j]for i in indices) for j in range(3)]
    dp={24:(0,0)}
    for start in range(23,-1,-1):
        options=[]
        for end in range(start+1,25):
            if end not in dp:continue
            # Rooms numbered 1-24, in 8-room floors. start counts completed rooms.
            trips=int(start>=8)+int(end>8)+sum(start<i<end for i in (8,16))
            loads=[share((0,1,2,29),1),
                share((*range(3,13),19,20,22,23,24,25),(end-start)/24),
                share(range(13,19),trips/3)]
            if start:loads.extend([share((3,12),1/12),share((20,),2/55.5)])
            if end<24:loads.append(share((3,),1/12))
            else:loads.append(share((26,0,27,28,29),1))
            tm,a,b=map(fsum,zip(*loads))
            if max(a+v[21][1]+2,b+v[21][2]+2)>energy:continue
            cost=tm+25*(end<24)+30*per_leg_delay+dp[end][0]
            options.append((cost,1+dp[end][1]))
        if options:dp[start]=min(options)
    if 0 in dp:return dp[0][0]+30*(not per_leg_delay),dp[0][1]
    return None,0
for r in table('RS_schedule'):
    t,n=itinerary(r['case'],caps[r['state']])
    assert n==int(r['n'])
    if n:close(t,r['minutes'])
    if r['state']=='aged0':
        u,j=itinerary(r['case'],caps['aged0'],True)
        print(r['case'],'pairs,min with one wait,min if each leg waits',n,round(t,2),round(u,2))
peaks=table('RS_stress')
both=defaultdict(list)
for r in peaks:
    v0,z,power=map(float,(r['Voc'],r['R'],r['source_W']))
    # Use maximum DC power constrained to healthy voltage and current.
    b=min(20,(v0-40.5)/z)
    bound=(v0-z*b)*b
    head=r['margin48_W']
    match=power<=bound+1.e-7 and float(r['margin24_W'])>=0 and (head=='-' or float(head)>=0)
    assert match==bool(int(r['screen'])),r
    load=tuple(r[k]for k in ('T','n','thermal','arm','head_W','Voc','R'))
    both[load].append(match)
assert all(len(v)==2 for v in both.values())
print('Stress branches',len(peaks),'simultaneous pass',sum(all(v)for v in both.values()),'/',len(both))
for r in peaks:
    if (r['T'],r['n'],r['thermal'],r['arm'],r['Voc'],r['R'])==('20','7.64','0','242','44','0.2')and float(r['head_W'])>110:
        print('44V, .2 ohm, 242W arm, 20Nm comparison',r['branch'],r['source_W'],'W',r['V'],'V')

yaw=Path(sys.argv[2])/'power39.csv'
with yaw.open()as f:yd=[r for r in csv.DictReader(f)if r['control']=='18' and r['cycles_min']=='4']
by={int(r['brake']):float(r['peak'])for r in yd}
row=next(r for r in peaks if (r['branch'],r['T'],r['n'],r['thermal'],r['arm'],r['Voc'],r['R'])==('A','20','7.64','0','242','44','0.2')and float(r['head_W'])>110)
close(by[90],row['head_W'])
w=float(row['source_W'])+(by[100]-by[90])/.82
print('L39 larger brake, same challenge at 18W control. Additional rail margin assumed zero.')
print('Utility input %.3f W. Guard headroom %.3f W. Bus %.4f V. Max R %.4f ohm.'%(w,40.5*(44-40.5)/.2-w,(44+sqrt(44*44-.8*w))/2,40.5*3.5/w))
print('Hourly 25 W yaw allowance. Size 90 and 100 average electrical deltas W',*[round(float(r['average_full'])-25,3)for r in yd])
print('Illustrative sample: 1355.4 Wh x .544 =',round(1355.4*.544,2),'Wh. Metered 3h at 130kg limiting margin',round(1355.4*.544-max(typ['mixed3','metered']),2),'Wh.')
print('No parallel pack, no automatic recharge or actual operation assumed.')

