"""Offline regression check. No hardware interface."""
from pathlib import Path
import csv,sys,math
from decimal import Decimal
import cadquery as cq
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
if not __debug__:raise RuntimeError('Use Python without -O')
def get(key):
    with (root/(key+'.csv')).open()as f:return list(csv.DictReader(f))
counts={'fit':dict(station=14,tools=20,inside=29,margins=17,outer=28,pack_near=852,packs=10,park=12,references=8,route=34,route_near=10,stroke=41),
    'peer':dict(center=30,combined=64,entry=24,peer=30,seat=208,states=47),
    'mission':dict(events=252,sorties=144,fallback=84,replacement=12),'g41':dict(demand=384,stop=160,upper=16)}
n=0
for cat,ix in counts.items():
    for k,v in ix.items():
        a=get(cat+'/'+k)
        assert len(a)==v and all(q.get('release')=='0'and None not in q and None not in q.values()for q in a),k
        n+=v
for k in ('station','references','tools'):
    p=cq.Shape.importBrep(str(root/'fit'/(k+'.brep')))
    assert p.isValid() and len(p.Solids())==counts['fit'][k]
    for t,row in zip(p.Solids(),get('fit/'+k),strict=True):assert abs(t.Volume()-float(row['mm3']))<.001
for k in ('station','inert','open','parked'):
    isfit=k=='station'
    z=cq.importers.importStep(str(root/('fit'if isfit else'peer')/(k+'.step'))).val()
    index=get('fit/station')if isfit else [r for r in get('peer/states')if r['state']==k]
    assert z.isValid()and len(z.Solids())==len(index)and abs(z.Volume()-sum(float(t['mm3'])for t in index))<.01
    print(k,len(index))
for key in ['peer/center','peer/peer']:
    assert all(int(q['hits'])==0 for q in get(key))
bad=[r for r in get('peer/combined')if int(r['hits'])]
assert len(bad)==3 and sum(int(t['hits'])for t in bad)==5 and all(t['set']=='forbidden_live_route'for t in bad)
assert sum(int(r['hits'])>0 for r in get('peer/seat'))==28
assert all(float(t['overlap_mm3'])==0 for t in get('fit/route_near'))
assert [int(t['conflicts'])for t in get('fit/packs')]==[0,36,27,57,80,91,112,132,118,142]
assert all(float(r['gap_mm'])>0 for r in get('fit/margins')if r['reference']!='Q1')
for key,mm in [('Q_1_',596.884761),('Q_-1_',651.131648)]:
    assert abs(sum(float(q['length_mm'])for q in get('fit/route')if q['segment'].startswith(key))-mm)<.00001
assert all(int(r['coincidence_screen'])==0 for r in get('mission/sorties'))
for k,v in [('N40',-246.01082),('N50',38.78623),('N60',323.45970)]:
    t=[r for r in get('mission/events')if r['pack']==k and r['profile']=='combined']
    assert abs(sum(float(r['seconds'])for r in t)/60-469.37856)<.00001
    assert abs(sum(float(r['chemical_Wh'])for r in t)+v-int(k[1:])*48*.6)<.0001
    assert all(abs(float(q['chemical_Wh'])-float(q['A'])*42*float(q['seconds'])/3600)<.00001 for q in t)
assert abs(min(float(q['least_margin75'])for q in get('mission/fallback')if q['pack']=='N40' and q['profile']=='combined')-208.42577)<.0001
assert [int(r['eligible'])for r in get('g41/upper')]==[16]*4+[2]*4+[15]*4+[0]*4
assert [int(r['balanced'])for r in get('g41/stop')if(r['R'],r['mu'],r['y'],r['contact'],r['h'])==('0.1','0.35','0.08','22.2','0.00635')]==[15,0,0,0,0]
if (root/'delta.csv').exists():
    delta=get('delta')
    assert len(delta)==len(set(r['option']for r in delta))==20
    for r in delta:
        assert r['canonical']=='EXCLUDED'and r['release']=='0'
        if r['unit_USD']!='TBD':assert Decimal(r['quantity'])*Decimal(r['unit_USD'])==Decimal(r['extended_USD'])
        else:assert r['extended_USD']=='TBD'
    n+=len(delta)
print('checked',n,'rows, physical hold unchanged')
