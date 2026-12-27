# SPDX-License-Identifier: MIT
"""Independent L48 mass, parked layout, electrical and shop checks."""
import csv,sys
from pathlib import Path
def rows(name):
    with (Path(sys.argv[1])/(name+'48.csv')).open(encoding='utf-8-sig')as s:return list(csv.DictReader(s))
def eq(a,b):
    assert abs(a-float(b))<1e-5,(a,b)
Zmin=min(float(r['bounds'].split()[2])for t in ('rim','tube','loom') for r in rows(t))
n=sum(len(rows(t)) for t in ('rim','tube','loom'))
assert n==111
pairs=0
for r in rows('park'):
    raw=list(map(float,r['assembly'].split()))
    for u,v in zip(raw[3:],(630,629.7,1219.2)):
        eq(u-raw.pop(0),v)
    q=[x for x in rows('parkPairs')if x['pose']==r['pose']]
    assert len(q)==n and all(int(x['n'])==int(r['new'])and int(x['hits'])==0 for x in q)
    eq(int(r['new'])*n,r['cross'])
    gap=Zmin-float(r['added_bounds'].split()[5])
    assert gap>0
    pairs+=int(r['cross'])
    print(r['pose'],int(r['cross']),'comparisons, changed groups only. Axial separation at least %.3f mm on rounded bounds'%gap)
assert pairs==26196
d=rows('delta')
gross=sum(float(r['kg']) for r in d)
q=rows('mass')[0]
eq(gross,q['nominal'])
for t in ('rim','tube','loom'):
    eq(sum(float(r['kg'])for r in rows(t)),sum(float(r['kg'])for r in d if r['group']==t))
print('Incomplete head %.6f kg vs L47 %.6f and parked L42 %.6f'%(gross,gross-float(q['vsL47']),gross-float(q['vsPark'])))
groups=('support','rails','head','audio','yaw')
lines=[r for r in rows('BOM')if r['group']in groups]
known=sum(float(r['extended'])for r in lines if r['currency']=='USD'and r['extended']!='TBD')
missing=sum(r['extended']=='TBD'for r in lines)
for q in rows('cost'):
    if q['group']!='installed':continue
    eq(known,q['knownUSD']);eq(missing,q['unknown'])
    tally=known
    for r in rows('shop'):
        if r['mode']==q['scenario']and r['group']in groups:
            tally+=int(r['hours'])*float(r['rate'])+float(r['allowance'])
    eq(round(tally,2),q['partial'])
    print(q['scenario'],'references USD %.2f, modeled incl shop %.2f, %d unpriced'%(known,tally,missing))
cases=rows('power')
ok=direct=0
for r in cases:
    monitor,motor,mul,hold,pulse,ms=(float(r[k]) for k in ('mon','motor_A','Rmul','H','pickV','pulse_ms'))
    P=10.1+(.72+monitor+1.5*motor)/.85
    R=46.45*mul
    wire=P+pulse**2/(R*.85)
    seq=P+max(5,hold**2/(R*.85))
    holdW=P+hold**2/(R*.85)
    E=.5*.044*.8*(32**2-27**2)*.85
    eq(wire,r['direct']);eq(seq,r['sequenced']);eq(holdW,r['hold'])
    direct+=wire<=25
    inside=seq<=25 and hold>=12 and E>=pulse**2*ms/1000/R
    eq(inside,r['inside']);ok+=inside
    if (monitor,motor,mul,hold,pulse,ms)==(6.16,.07,1,13.2,24,34):
        print('Nominal direct %.3f W, separate %.3f W, if recharge overlaps hold %.3f W'%(wire,seq,holdW+5))
print(len(cases),'stationary supply cases',direct,'meet 25 W directly,',ok,'meet sequenced screen. No timing guarantee.')
