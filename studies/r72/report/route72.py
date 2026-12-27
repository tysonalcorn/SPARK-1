# SPDX-License-Identifier: MIT
"""Stress-placement replay for fully charged sets. No field or autonomous charging credit."""
import csv,sys,itertools
from pathlib import Path
def read(n):
    with (Path(sys.argv[1])/(n+'.csv')).open()as f:return list(csv.DictReader(f))
p=[p for p in read('duty') if p['id']=='B44' and p['route']=='survey']
cap=.64*(1355.4-3.281*39.5)
def itinerary(sizes):
    # Equal room allocation, count both elevator transitions from one side.
    end=list(itertools.accumulate(sizes))
    assert end[-1]==24
    trials=[]
    for stress in range(len(sizes)):
        for doors in ([8,16],[9,17]):
            total=(len(sizes)-1)*(25+12)
            for i,n in enumerate(sizes):
                weighted=[]
                for q in p:
                    stage=q['stage']
                    f=n/24
                    if stage in ['start','localize','retreat','isolate']:f=1
                    if stage in ['review','authorized export']:f=(i==len(sizes)-1)
                    if stage in ['hold','extra contact','yield','detour','moving revisit']:f=(i==stress)
                    if stage in ['car approach','car path','car sill','ride and wait','button']:
                        f=sum(end[i]-n < d <= end[i] for d in doors)/2
                    weighted.append((q,f*float(q['s'])))
                total+=sum(t/60 for _,t in weighted)
                weighted.append((next(q for q in p if q['stage']=='interroom'),360*((i>0)+(i<len(sizes)-1))))
                for rail in 'DU':
                    load=sum(float(q[rail])*t for q,t in weighted)/3600
                    trials.append((1.05*load,i+1,rail,stress+1))
    return max(trials),total
for row in read('schedule'):
    if row['id']!='B44' or float(row['refill_min'])!=0 or row['env']!='warm':continue
    plan=row['size']
    (need,leg,rail,stress),mins=itinerary(list(map(int,plan.split('-'))))
    assert abs(mins-float(row['upperElapsed']))<1.e-5
    assert abs(cap-need-float(row['worstNet']))<1.e-5
    print('%s %.2f min, one least-margin leg %d %s warm %+.2f Wh, mild %+.2f Wh.'%(plan,mins,leg,rail,cap-need,.85*cap-need))
    if plan=='7-6-6-5': print('Just %.3f percent additional leg demand exhausts warm margin.'%(100*(cap/need-1)))
print('Exchanges require staff. Return distances, loaded sills, repeated access and capture quality remain unresolved.')

