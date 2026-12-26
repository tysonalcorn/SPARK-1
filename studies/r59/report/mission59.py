"""SPARK-1 R59. Offline arithmetic, no hardware control. Pass EE57 tables, then L34 tables."""
from csv import DictReader
from pathlib import Path
from collections import defaultdict
from math import ceil,sqrt
import sys
p,l=map(Path,sys.argv[1:])
def table(n,root=p):
    return list(DictReader((root/(n+'.csv')).open()))
by=defaultdict(list)
for r in table('route57'):
    assert r['support']=='mobile' and int(r['side'])==2
    by[int(r['delay_field']),int(r['field'])].append(r)
stops=table('stops')
U={r['case']:float(r['W']) for r in table('cold34',l) if float(r['R'])==.08625 and r['arm']=='242'}
# Cold envelope. Each source powers its own rail. Independent stable branch of the constant power solution.
knots=[(0,53),(1,51.6),(5,50.5),(10,48.35),(15,46.4),(18,45.1),(20,44.4),(25,42.3),(27,40.6),(29.281,37)]
def v(q,w,tail=0.):
    h=q/.75
    for (i,x),(j,y) in zip(knots,knots[1:]):
        if i<=h<=j:
            e=x+(y-x)*(h-i)/(j-i)-2.2-.08625*tail
            return .5*(e+sqrt(e*e-4*.08625*w))
    raise ValueError(h)
def field(events,rail,extra=0.,dt=5):
    q=elapsed=wh=moving=0.; deskmin=1.e9
    drive=rail=='D'
    pulse=max(float(x['D_W']) for x in events)
    for e in events:
        period=float(e['seconds'])
        w=float(e[rail+'_W'])+extra
        if drive and float(e['D_W'])==0:continue
        wh+=w*period/3600
        n=ceil(period/dt)
        for i in range(n):
            q+=w*period/(3600*n*v(q,w))
        elapsed+=period/60
        if float(e['D_W']):moving=q
        elif not drive:deskmin=min(deskmin,v(q,w))
    if drive:floor=v(q,pulse+extra)
    else:floor=min(deskmin,v(moving,U['fixed']+.5+extra,1.355),v(moving,U['high']+extra))
    assert ((pulse+extra)/floor if drive else max((U["fixed"]+.5+extra)/floor+1.355,(U["high"]+extra)/floor,max(float(e["U_W"])+extra for e in events)/floor))<20
    return q,floor,wh
totals=[]; ceilings=[]
for delay in range(1,5):
    rooms=set();groups=[];trips=[];q=[];wh=[];seconds=0;hold=0;export=0
    for leg in range(1,5):
        seq=by[delay,leg]
        row,=[r for r in stops if (r['support'],r['side'],int(r['delay_field']),int(r['field']))==('mobile','2',delay,leg)]
        tags=[e['event']for e in seq]
        new={e for e in tags if '/R'in e}
        assert rooms.isdisjoint(new)
        rooms|=new;groups.append(len(new))
        trips.extend(e for j,e in enumerate(tags) if e.startswith('lift') and e!=tags[j-1])
        seconds+=sum(float(e['seconds']) for e in seq)
        export+=tags.count('authorized export')
        hold+=sum(float(x['seconds'])for x in seq if x['event']=='hold')
        pair=[];used=[]
        for rail in 'UD':
            ah,guard,energy=field(seq,rail)
            assert abs(ah-float(row[rail]))<.0001 and abs(guard-float(row[rail+'guard']))<.0001
            assert abs(energy-float(row[rail+'Wh']))<1.e-5
            assert ah<15.6 and guard>=40.5
            pair.append(ah);used.append(energy)
            if leg==delay:
                lo,hi=0,45
                for _ in range(22):
                    x=.5*(lo+hi)
                    a,g,_=field(seq,rail,x)
                    if g>=40.5 and a<=15.6:lo=x
                    else:hi=x
                ceilings.append((lo,rail,leg))
        q.append(pair);wh.append(used)
    assert rooms=={'F%02d/R%02d'%(i,j)for i in (1,2,3) for j in range(1,9)}
    assert groups==[7,7,6,4] and hold==1800 and export==1
    assert trips==['lift 1>2','lift 2>3','lift 3>1']
    totals.append(seconds/60)
    print('Delay',delay,'active min %.3f'%totals[-1],'U/D total Ah %.3f / %.3f'%tuple(map(sum,zip(*q))),
          'U/D Wh %.1f / %.1f'%tuple(map(sum,zip(*wh))))
    # Physical optimistic bound on pair recharge time from energy. Assumes simultaneous 5A at 54.6 V, no losses.
    lower=max(sum(z)for z in zip(*wh))/54.6-15.6
    lastQ=15.6
    segments=[.75*x for x,_ in knots if x<lastQ/.75]+[lastQ]
    openwh=sum((v(aa,0)+v(bb,0))*(bb-aa)/2 for aa,bb in zip(segments,segments[1:]))
    modelmins=max((sum(z)-openwh) for z in zip(*wh))*60/(5*v(0,0))
    qmin=(max(sum(z)for z in zip(*q))-15.6)*60/5
    print('same legs, cold monotone fresh-pack bound min charge %.2f incl work %.2f'%(qmin,qmin+totals[-1]))
    print('absolute optimistic charge min at 54.6 V %.2f, cold OCV budget Wh %.2f, cold charge min %.2f, total min %.2f'%(60*lower/5,openwh,modelmins,modelmins+totals[-1]))
for r in 'UD':
    t=min((x,j)for x,k,j in ceilings if k==r)
    print(r,'continuous extra DC allowance at its limiting delayed leg, same input on pulses %.3f W, field %d'%t)
print('eligible delay assignments within four, worst rails')
for support in ['mobile','base']:
    for side in (2,8):
        rows=[r for r in stops if r['support']==support and int(r['side'])==side]
        eligible=[all(float(r['U'])<=15.6 and float(r['D'])<=15.6 and min(float(r[a+'guard'])for a in 'UD')>=40.5 and int(r['complete']) for r in rows if int(r['delay_field'])==d)for d in range(1,5)]
        print(support,side,sum(eligible),'U %.4f D %.4f Vmin %.4f'%(max(float(r['U'])for r in rows),max(float(r['D'])for r in rows),min(float(r[a+'guard'])for r in rows for a in 'UD')))
cases=table('schedule')
for a in cases:
    k=int(a['stock']);m=float(a['exchange']);tr=float(a['transit_oneway'])
    rows=sorted((r for r in stops if all(r[f]==a[f]for f in ('support','side','delay_field'))),key=lambda r:int(r['field']))
    assert len(rows)==4
    finish=0;ready={};free=dict(U=0,D=0)
    for i,f in enumerate(rows):
        if i>0:finish=max(finish,ready.get(i-k,0))+m
        finish+=float(f['plan'])
        if i+k<4:
            for rail in 'UD':
                start=max(finish+m+tr+float(a['rest']),free[rail])
                free[rail]=start+float(a['tail'])+60*float(f[rail])/float(a['rate'])
            ready[i]=max(free.values())+tr
    assert abs(finish-float(a['min_total']))<.00001
print('calendar replays',len(cases))
for i in range(1,5):
    f=lambda pace:[float(r['min_total']) for r in cases if r['support']=='mobile'and r['side']=='2'and r['stock']==str(i)and r['pace']==pace]
    print('pairs',i,'planning %.1f..%.1f min, slow %.1f..%.1f min'%(min(f('planning')),max(f('planning')),min(f('slow')),max(f('slow'))))
print('No release. Calendar equality is conditional on equipment, staff, support sites, transfer time and independent charging capacity.')

print("Rebuild the stationary service room variant using the recorded six phases of a lift ride")
lift=[e for e in by[1,2] if e['event']=='lift 1>2']
assert len(lift)==6
for dist in (2,8):
    margins=[]
    for delay in range(1,5):
        sets=[];sec=0.;trips=0
        for field_no in range(1,5):
            seq=[]
            for e in by[delay,field_no]:
                if e['event']=='out from safe alcove' and field_no>=3:
                    seq.extend(lift);trips+=1
                if e['event']in ('safe alcove return','out from safe alcove'):
                    e=dict(e,seconds=60*dist)
                seq.append(e)
                if e['event']=='safe alcove return' and field_no in [2,3]:
                    seq.extend(lift);trips+=1
            got,=[t for t in stops if t['support']=='base'and int(t['field'])==field_no and int(t['delay_field'])==delay and int(t['side'])==dist]
            sec+=sum(float(x['seconds'])for x in seq)
            pair=[]
            for r in 'UD':
                q,vmin,wh=field(seq,r)
                assert abs(q-float(got[r]))<.0001 and abs(vmin-float(got[r+'guard']))<.0001
                pair.append(q)
                if field_no==delay:
                    lo,hi=-10.,60.
                    for _ in range(18):
                        a=(lo+hi)/2
                        b,c,_=field(seq,r,a)
                        if b>15.6 or c<40.5:hi=a
                        else:lo=a
                    margins.append((lo,r,field_no))
            sets.append(pair)
        assert trips==4
        K=(max(sum(r)for r in zip(*sets))-15.6)*12
        print('base side %d delay %d active %.2f min charge optimistic %.2f total %.2f'%(dist,delay,sec/60,K,K+sec/60))
    for r in 'UD':
        x,j=min((x,j)for x,k,j in margins if k==r)
        print('base side',dist,r,'extra battery watts %.3f'%x,'field',j)
print('Each case has one 30 minute wait, no delay on every stop. No energized or autonomous qualification.')

