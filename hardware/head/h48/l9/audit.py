"""Reconcile published inputs, L9 assembly, service evidence and stock units offline."""
from collections import Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

here=Path(__file__).resolve().parent
root=here.parents[3]
if not __debug__:
    raise RuntimeError('Enable assertions')


def rows(name,n):
    with (here/name).open(encoding='utf-8-sig',newline='') as f:
        a=list(csv.DictReader(f))
    assert len(a)==n and all(None not in r and None not in r.values() for r in a),name
    return a


def number(table,k):
    return min(D(str(r[k]))for r in table)


def integrity():
    assert sha256((here.parent/'l8/SHA256SUMS').read_bytes()).hexdigest()=='9640e7ed80dc64feb727c907f8e20b71601a116c5ecc517ad8dee6aac5172d64'
    for base in (root,here.parent/'l8',here):
        paths=[]
        for row in (base/'SHA256SUMS').read_text().splitlines():
            digest,k=row.split('  ',1)
            file=base/k
            assert file.resolve().is_relative_to(base) and not file.is_symlink()
            assert sha256(file.read_bytes()).hexdigest()==digest,k
            paths.append(k)
        assert len(paths)==len(set(paths))
        if base==here:
            manifest=rows('MANIFEST.csv',len(paths)-1)
            assert sorted(paths)==sorted(['MANIFEST.csv']+[r['file'] for r in manifest])
            for r in manifest:
                b=(base/r['file']).read_bytes()
                assert int(r['bytes'])==len(b) and sha256(b).hexdigest()==r['sha256']
    print('Public inputs and both review directories match recorded digests.')


def assembly():
    current={r['id']for r in rows('../l8/review/positions.csv',2058)}
    changes=rows('cad/register.csv',52)
    gone={r['replaces'] for r in changes if r['replaces']}
    new=[r['id']for r in changes]
    assert len(gone)==12 and gone<current and len(set(new))==52 and not current.intersection(new)
    assert len((current-gone).union(new))==2098
    for owner,grams in [('frame','5.593024'),('head','91.53374')]:
        assert abs(sum(D(r['change_g'])for r in changes if r['owner']==owner)-D(grams))<D('.00002')
    for name,ids in [('N9',new),('coupons',[r['id']for r in rows('cad/coupons.csv',11)])]:
        with ZipFile(here/('cad/'+name+'.zip'))as z:
            assert not z.testzip() and z.read('parts.txt').decode().splitlines()==ids
    with ZipFile(here/'cad/trials.zip')as z:
        trials=rows('cad/trials.csv',4)
        assert not z.testzip() and sorted(z.namelist())==sorted(r['mesh']for r in trials)
        for r in trials:
            assert len(z.read(r['mesh']))==84+50*int(r['triangles'])
            assert abs(D(r['relative_error']))<D('.00018')
    sections=rows('results/sections.csv',520)
    assert sum(int(r['isolated'])for r in sections)==0
    assert sorted(Counter(r['mesh']for r in sections if D(r['outside_prior_mm2'])>0).values())==[21,22,22,37]
    joints=rows('results/joints.csv',399)
    assert all(D(r['common_mm3'])<=D('0.00001')for r in joints)
    paths=rows('results/access.csv',220)
    assert len({r['case'] for r in paths})==220
    assert all(r['found']==r['expected'] and r['match']=='1' for r in paths)
    assert sum(bool(r['found'])for r in paths)==20
    for how,blocked in [('_open_',False),('_closed_',True)]:
        hits=[bool(r['found'])for r in paths if how in r['case']]
        assert hits==[blocked]*8
    cap=rows('cad/door-stack.csv',128)
    assert [number(cap,k)for k in ['pocket_floor_gap','withdrawn_gap','pin_gap']]==[D('1.15'),D('.75'),D('.675')]
    t=rows('cad/threads.csv',192)
    for spec,min_tip,min_full in [('8 broad','.78','4.68'),('5 broad','1.45','5.45'),
                                   ('8 screened','1.3','6.0875'),('5 screened','1.75','6.30')]:
        group=[r for r in t if r['spec']==spec]
        assert number(group,'tip_inset')==D(min_tip) and number(group,'usable')==D(min_full)
    print('2,098 occurrences, 399 changed pairs, 220 path results, 320 fastener corners and 520 mesh sections.')


def challenges():
    yaw=next(r for r in rows('restraint/yaw.csv',6)if D(r['yaw_deg'])==1)
    assert yaw['verdict']=='interference' and D(yaw['raw_common_mm3'])==0 and D(yaw['sphere_bound_mm3'])>D('.004')
    low=next(r for r in rows('keeper/alignment.csv',15) if r['case']=='low_fixed_limit')
    assert D(low['tab_bound_mm'])==D('-.12') and D(low['gate_common_mm3'])>2
    lost=next(r for r in rows('power/limits.csv',240) if r['case']=='lost_limits'and
              [r[k]for k in ['input_V','pair_ohm','eta','stages']]==['18','0.15','0.85','0'])
    assert D(lost['unrestricted_A'])==D('5.7102906')
    for f in (here/'power').glob('*.csv'):
        with f.open()as s:
            assert all(r.get('release','0')=='0'for r in csv.DictReader(s))
    pulse=rows('power/forward.csv',120)
    good=[D(r['upper_A'])for r in pulse if int(r['active'])>=3 and int(r['minimum_uH_each'])==70 and int(r['total_delay_us'])<=4]
    assert len(good)==24 and max(good)==D('4.914144')
    laser=rows('survey/laser.csv',1080)
    for z in ['635.8','637.8','639.8']:
        assert [int(r['azimuth_deg'])for r in laser if r['z']==z and r['first']!='-']==[*range(64),*range(276,360)]
    assert all((r['first']=='-')==(r['omitted_shutter']=='1') for r in rows('survey/depth.csv',5643))
    assert all(r['first']=='-' for r in rows('survey/outer.csv',1377))
    print('Yaw, low-rise and lost-limit failures retained. 8,100 ray records checked.')


def ledgers():
    with (root/'BOM.csv').open(encoding='utf-8-sig',newline='') as f:
        public=list(csv.DictReader(f))
    assert public and len(public)==len({r['line_id'] for r in public})
    # Check the current parked hardware against the occurrence map where present.
    owners=root/'validation/bom-occurrences.csv'
    if 'prior_line' in public[0]:
        with owners.open(encoding='utf-8-sig',newline='') as f:
            occurrence=list(csv.DictReader(f))
        owner={r['cad_id']:r['line_id'] for r in occurrence}
        assert len(owner)==len(occurrence)==2033
        assert set(owner.values())<={r['line_id'] for r in public}
    mapping=rows('bom/coverage.csv',528)
    assert {r['rollup_reference']for r in mapping}<={r.get('prior_line',r['line_id']) for r in public}
    stock=rows('bom/stock.csv',73)
    for scope,n,m,p in [('S30',242,792,36),('L9',245,857,40),('BODY',41,128,10)]:
        data=rows('bom/'+scope+'.csv',n)
        assert len(data[0])==14 and list(data[0])==list(public[0])[:14]
        ref=[r for r in mapping if r['scope']==scope]
        assert [r['line_id']for r in ref]==[r['line_id']for r in data]
        ids=[k for r in ref for k in r['cad_ids'].split('|')]
        assert len(ids)==len(set(ids))==m
        if 'prior_line' in public[0] and scope=='S30':
            for record in ref:
                assert all(owner[part]==record['line_id'] for part in record['cad_ids'].split('|')),record['line_id']
        cost=[r for r in data if r['extended_price']]
        assert len(cost)==p
        for r in data:
            url=r['evidence']
            assert url.startswith('https://') or (root/url).is_file(),url
        for r in cost:
            assert abs(D(r['extended_price'])-D(r['unit_price'])*D(r['quantity']))<D('.000001')
            assert D(r['unit_price'])>0
        usd=[r for r in cost if r['currency']=='USD']
        total=sum(D(r['extended_price']) for r in usd)
        if scope=='BODY':
            assert total==D('565.15')
        else:
            assert total==D('465.978201867') and len(usd)==36
            assert sum(D(r['extended_price'])for r in usd if r['reference_date'])==D('411.860601867')
            basket=[r for r in stock if r['scope']==scope]
            assert sorted(k for r in basket for k in r['lines'].split('|'))==sorted(r['line_id']for r in cost)
            assert sum(D(r['stock_cost']) for r in basket if r['currency']=='USD')==D('540.5189')
        print(scope,n,'lines',m,'unique IDs',p,'priced rows across currencies')
    with tempfile.TemporaryDirectory()as scratch:
        subprocess.run([sys.executable,'-B',str(here/'bom/ledger.py'),scratch],check=True,stdout=subprocess.PIPE)
        for f in Path(scratch).glob('*.csv'):
            assert f.read_bytes()==(here/'bom'/f.name).read_bytes(),f.name
    print('BOM regeneration agrees. No physical release.')


if __name__=='__main__':
    integrity()
    assembly()
    challenges()
    ledgers()
