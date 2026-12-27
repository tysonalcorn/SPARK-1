# SPDX-License-Identifier: MIT
"""Join module, tool and pair identities. Host quantities are table checks, not CAD reimport."""
import csv,sys
from pathlib import Path
from collections import Counter

s,t=map(Path,sys.argv[1:])
def read(name,p=s):
    rows=list(csv.DictReader((p/(name+'.csv')).open()))
    assert rows and all(r['release']=='0' for r in rows)
    return rows
def address(r):
    return r['STEP']+'#'+r['ordinal']

plan={r['module']:r for r in read('sequence')}
a={r['id']:r for r in read('assembly')}
m={r['id']:r for r in read('modules')}
receipt={r['id']:r for r in read('receipt')}
assert len(plan)==57 and len(m)==2389 and a.keys()==m.keys()==receipt.keys()
assert len(set(address(r) for r in a.values()))==len(a)
prior={}
for k,r in sorted(plan.items(),key=lambda x:int(x[1]['phase'])):
    deps=set(r['review_after'].split())-{'-'}
    assert deps<=prior.keys() and int(r['phase'])==max([0]+[int(plan[n]['phase']) for n in deps])+1
    prior[k]=deps.union(*(prior[n] for n in deps))
    cases=[q for q in a.values() if q['STEP']==k]
    assert sorted(int(q['ordinal']) for q in cases)==list(range(1,int(r['count'])+1))
    assert sum(q['change']=='change' for q in cases)==int(r['revised'])
    assert all(q['phase']==r['phase'] and q['review_after']==r['review_after'] for q in cases)
for n,r in a.items():
    q=receipt[n]
    assert m[n]['brep_index']==r['native_index'] and m[n]['module']==r['STEP']==q['module']
    assert r['ordinal']==q['ordinal'] and r['change']==m[n]['geometry']
    assert q['source_valid']==q['STEP_valid']==q['in_band']=='1'
    assert abs(float(q['checked_mm3_diff']))<.008
    assert abs(float(q['bbox_maxdiff']))<.000001
assert sum(r['change']=='change' for r in a.values())==62
diff=[r['STEP'] for n,r in a.items() if m[n]['phase']!=r['phase']]
print(f'2389 identities in 57 modules, 62 changes. The revised sequence supersedes inherited ranks in {len(diff)} rows across {len(set(diff))} modules.')
pairs={(r['id_A'],r['id_B']):r for r in read('joints')}
assert len(pairs)==len(read('interfaces'))==78
for r in read('interfaces'):
    q=pairs.pop((r['first'],r['second']))
    for suffix,part in [('A','first'),('B','second')]:
        item=a[r[part]]
        assert item['native_index']==r['native_'+suffix]
        assert address(item)==r['STEP_'+suffix]==q['module_'+suffix]
    assert float(q['common_mm3'])==0
    if q['legacy_mm']!='TBD':assert abs(float(q['legacy_mm'])-float(q['STEP_mm']))<.001
assert not pairs
print('78 pairs resolve to the same occurrence IDs, with zero reported overlap. No new whole-host boolean test.')
aliases={r['G77_id']:r for r in read('lower_crosswalk')}
assert len(aliases)==len(read('module_map',t))==374
for r in read('module_map',t):
    q=aliases[r['id']]
    assert [r[c]for c in ['item','unit_index','scope']]==[q[c]for c in ['G77_scenario_item','candidate_unit','scope']]
    assert q['STEP']==address(a[q['id']])
    assert q['native_index']==a[q['id']]['native_index']
    if r['item']=='1006':assert abs(float(m[q['id']]['mm3'])-74609.43979964)<1e-5
axes={r['id']:r for r in read('axis_order',t)}
roles=set()
for r in read('lower_joints'):
    k=r['G77_axis']
    spec=axes[k]
    assert spec['step']==r['stage'] and spec['bolt']==r['joint']
    assert spec[r['role']]==r['G77_item']
    q=aliases[r['G77_item']]
    assert all(r[c]==q[c] for c in ['STEP','id','native_index'])
    roles.add((k,r['role']))
assert roles=={(k,r) for k in axes for r in ('id','stud','sleeve','washer')}
affected=Counter()
edges=set()
for k,r in axes.items():
    wheel=a[aliases[k]['id']]['STEP']
    for blocker in set((r['late_socket_hits']+' '+r['late_holder_hits']).split()):
        mod=a[blocker]['STEP']
        assert wheel in prior[mod],(blocker,mod,wheel)
        affected[blocker]+=1
        edges.add((wheel,mod))
print(f'374 lower rows and 128 fastener roles matched. Four original reference receivers retained. All {len(affected)} blocking bodies follow their stations across {len(edges)} module pairs.')
print('Late blocker per joint counts',sorted(affected.items()))
print('Orders within modules, physical reaction access, counterholding, retention and service remain open.')
w={r['case']:float(r['kg']) for r in read('weights')}
net=sum(w[k] for k in ('guide_net','EE75_stow','L52_eye'))
assert abs(net-w['combined_net'])<1e-8
print(f"Net {1000*net:+.3f} g. Existing allowances {w['allocated71']:.3f} kg, no prior credits {w['uncredited71']:.3f} kg, growth {w['growth71']:.3f} kg. No payload.")

