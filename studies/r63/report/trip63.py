# SPDX-License-Identifier: MIT
"""Check staffed recharge timing from exported upper/drive periods and room counts."""
import sys,csv
from pathlib import Path
from math import isclose
def load(name):
    with (Path(sys.argv[1])/(name+'.csv')).open()as f:return list(csv.DictReader(f))
def close(x,y):assert abs(x-float(y))<.00005,(x,y)
cases=load('dispatch')
phases=load('RS_phase')
capacity={'aged':921.6,'aged0':783.36,'cell46':763.776,'cold':584.064}
def itinerary(r,delay='one',overhead=0):
    t=[x for x in phases if x['route']=='survey' and x['case']==r['case'] and float(x['kg'])==130]
    assert [int(x['index'])for x in t]==list(range(30))
    n=int(r['sets'])
    eta=float(r['charger_frac'])
    nominal=float(r['allowance'])
    rooms=list(map(int,r['legs'].split('/')))
    assert sum(rooms)==24
    nextcharger=[0.,0.]
    packready=[0.]*n
    i=0;time=0;peak=0
    for k,count in enumerate(rooms):
        j=i+count
        outbound=(i>=8)+sum(i<f<j for f in (8,16))
        segments=outbound+(j>8)
        units=[]
        for u in range(30):
            repeat=int(u in [0,1,2,29])
            if u in [0,26,27,28,29]and j==24:repeat+=1
            if u in [*range(3,13),19,20,22,23,24,25]:repeat+=count/24
            if 13<=u<19:repeat+=segments/3
            if i:
                if u in (3,12):repeat+=2/24
                elif u==20:repeat+=2/55.5
            if j<24 and u==3:repeat+=2/24
            units.append(repeat*float(t[u]['s']))
        time=max(time,packready[k%n])+sum(units)/60
        if delay=='all':time+=30
        for channel,rail in enumerate(['upper','traction']):
            wh=(sum(seconds*float(p[rail])for p,seconds in zip(t,units))/3600+.5*float(t[21][rail])+2)*nominal
            peak=max(wh,peak)
            if k+n<len(rooms):
                nextcharger[channel]=max(time+25,nextcharger[channel])+60*wh/(240*eta)
                packready[k%n]=max(packready[k%n],nextcharger[channel]+15+overhead)
        if j!=24:time+=25
        i=j
    return time+(30 if delay=='one' else 0),capacity[r['state']]-peak
for r in cases:
    t,h=itinerary(r)
    close(t,r['minutes_plus_one_delay']);close(h,r['worst_margin']);assert h>=0
    close(1299.98*int(r['sets']),r['USD_bundles'])
print(len(cases),'staffed schedules reproduce reported margin, time and bundle pricing.')
print('130kg, 783.36 Wh each, conservative 65% net of nominal charging, 1.05x leg energy.')
for r in cases:
    if r['state']=='aged0'and float(r['charger_frac'])==.65 and float(r['allowance'])==1.05 and r['case'] in ('stock','metered','cold'):
        t,h=itinerary(r)
        many,_=itinerary(r,'all')
        print(r['case'],r['sets'],r['legs'],'margin Wh %.2f, min one/all waits %.2f/%.2f'%(h,t,many))
print('Two separate charging channels. Pack readiness and interlocked cool-down unproven. No autonomous credit.')

