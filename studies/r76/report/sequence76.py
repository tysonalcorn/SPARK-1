# SPDX-License-Identifier: MIT
"""Compare tool corridor IDs and rebuild length intervals. No tightening or release data."""
import csv, hashlib, sys
from itertools import product
from pathlib import Path

g,t=map(Path,sys.argv[1:])
def read(p,k):
    rows=list(csv.DictReader((p/(k+'.csv')).open(encoding='utf-8-sig')))
    assert rows and all(r['release']=='0' for r in rows)
    return rows
def eq(a,b):
    assert abs(float(a)-b)<1e-5,(a,b)

axes={r['id']:r for r in read(t,'axis_order')}
assert len(axes)==32
for r in read(g,'tool_axis'):
    assert all(x==axes[r['id']][k] for k,x in r.items())
def conflicts(p,k):
    a=read(p,k)
    assert len(a)==len({(r['nut'],r['tool']) for r in a})==256
    result={tool:{} for tool in {r['tool'] for r in a}}
    for r in a:
        assert r['nut'] in axes and (int(r['hit_count'])>0)==(float(r['mm3'])>0)
        if r['ids']:
            assert int(r['hit_count'])>0
            result[r['tool']][r['nut']]=r['ids']
        else: assert int(r['hit_count'])==0
    return result
assert not any(conflicts(g,'tool_path').values())
late=conflicts(t,'s71')
assert hashlib.sha256((t/'s71.csv').read_bytes()).hexdigest()=='4dc857d5f4f3ef70aae388e002fac81904723e67fb11de4bb6e502172a4e7f30'
sweep=late['Proto_sweep']
holders=late['holder_challenge']
rail={k for k,r in axes.items() if r['bolt']=='M6x70'}
assert len(sweep)==4 and len(holders)==12 and len(rail)==24
assert sweep.keys() < holders.keys() < rail
assert len(late['short_holder'])==9 and not late['short_insert']
for k,r in axes.items():
    assert sweep.get(k,'')==r['late_socket_hits'] and holders.get(k,'')==r['late_holder_hits']
    assert r['step'].startswith('2 rail') if k in rail else r['step'].startswith('4 keeper')
    assert r['sleeve'] and r['washer']
for side in ('LF','RF','LB','RB'):
    def members(key,rows):return [r for r in rows if r[key].startswith(side+'_')]
    pilots=members('part',read(t,'pin_axis'))
    face=members('part',read(t,'flange'))
    assert len(pilots)==2 and all(r['retention']=='HOLD' for r in pilots)
    assert len(face)==4 and all(r['usable_engagement']=='unknown' for r in face)
    assert len(members('id',axes.values()))==8
    for r in face:
        width=abs(float(r['head_seat'])-float(r['face']))
        eq(r['entry'],14-width)
        eq(r['model_end_reserve'],9.5-14+width)
        assert r['order']=='after both pins align before keeper'
print('24 rail joints, 8 keepers. All 256 early gauge rows clear. Late sweep binds on 4 of the 12 holder conflicts, 12 distinct joints. Short holder still binds on 9.')
print('8 model pilots unretained, 16 nominal flange threads with usable depth unknown. No holder or support qualification.')
# Test distinct endpoint combinations directly, independent of row order.
stacks=read(g,'stack')
for group,L in [('vertical',70),('keeper',120),('short_vertical',65),('short_keeper',115)]:
    vertical='vertical' in group
    length,thickness,metal=(.60,.2032,6.35) if vertical else (.70,.20,54.8)
    def endpoints(x,d):return [round(x-d,4),x,round(x+d,4)]
    cases=set(product(endpoints(L,length),endpoints(metal,thickness),endpoints(50.8,.889),(1.4,1.6,1.8),(4.7,5,6)))
    depth=[];projection=[]
    for r in stacks:
        if r['group']!=group: continue
        point=tuple(float(r[k]) for k in ('length','metal','rail','washer','nut'))
        cases.remove(point)
        bolt,angle,tube,washer,nut=point
        d=bolt-angle-tube-washer
        eq(r['seat_to_tip'],d)
        eq(r['after_two_pitches'],d-nut-2)
        eq(r['proto_hex'],15.875-d)
        depth.append(d)
        projection.append(d-nut)
    assert not cases and len(depth)==243
    print(f'{group} minimum projection {min(projection):.4f} mm, below two pitches {sum(x<2 for x in projection)}/243, minimum deep socket spare {15.875-max(depth):.4f} mm')
face=[r for r in read(g,'thread_reach') if r['site']=='face14']
assert len(face)==27
for r in face:
    entry=float(r['actual_length'])-float(r['material_stack'])
    eq(r['margin'],9.5-entry)
    eq(r['usable_after_debits'],entry-float(r['unusable_pitches']))
least=min(float(r['usable_after_debits']) for r in face)
margin=min(float(r['margin']) for r in face)
eq(least,5.0968)
eq(margin,1.2968)
print(f'Face14 model only. After two pitches {least:.4f} mm minimum usable, minimum end margin {margin:.4f} mm in a separate case.')
