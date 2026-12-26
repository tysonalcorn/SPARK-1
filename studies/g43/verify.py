# SPDX-License-Identifier: MIT
"""Audit delivered evidence. Use --replay DIR to recompute all tables from pinned peer artifacts."""
from common import *
from collections import Counter
def audit(d):
    def load(k):return read((d/(k+'.csv')).read_bytes())
    tables=list(d.glob('*.csv'))
    assert len(tables)==41
    rows=[r for t in tables for r in load(t.stem)]
    assert len(rows)==7492 and all(r['release']=='0'for r in rows)
    assert {r['file']:r['sha256']for r in load('inputs')}==PINS
    assert tuple(int(r['flagged']) for r in load('locations')if r['module']=='all')==(157,12,248)
    assert Counter(r['offset']for r in load('field') if r['hit']=='1')=={'0':9,'-10':2}
    assert abs(sum(float(r['kg'])for r in load('contents'))-17.951861)<.00002
    assert all(float(r['cg'])>300 for r in load('installed_balance') if r['pack']!='none')
    assert sum(int(r['positive'])for r in load('keeper'))==528
    assert sum(int(r['hit'])for r in load('interface'))==0
    assert sum(int(r['intersections'])for r in load('insertion'))==1
    assert sum(int(r['hits'])for r in load('approach'))==3
    assert sum(int(r['as_expected']) for r in load('loss'))==72
    assert len([r for r in load('support_match')if r['paired_lip_count']=='32'])==70
    assert all(float(r['extra'])<=5 for r in load('support_match') if r['paired_lip_count']=='32')
    assert min(float(r['minimum_new_edge_allowing_cut']) for r in load('escape'))>20
    assert len((d/'service-gauge.step').read_bytes())>300000
    from hermes import EXTRA
    assert {r['file']:r['sha256']for r in load('additional')}==EXTRA
    lifted=[r for r in load('hermes') if r['head']=='L21']
    assert not any(int(r['mass_and_high_cg_only'])for r in lifted)
    q=next(r for r in lifted if r['pack']=='N60' and float(r['z_mm'])==460 and float(r['unallocated_kg'])==10 and float(r['carried_kg'])==.5 and int(r['additional_control_kg'])==0)
    assert abs(float(q['z_high'])-316.7156)<.0001 and abs(float(q['max_base_z'])-73.527)<.0001
    assert Counter(r['zone']for r in load('hermes_zones') if r['hit']=='1')=={'outer357':1,'outer365':1,'above357':20}
    assert len(load('joint_parts'))==130 and len(load('joint_demand'))==801
    assert {r['part'] for r in load('joint_parts') if r['kg_reference']=='TBD'}=={'G23_palm'}
    for mass,qty in [(0,35),(.25,37),(.5,37)]:
        assert sum(int(r['exceeds']) for r in load('joint_demand') if r['task']=='pull' and r['joint']=='E' and float(r['missing_gripper_kg'])==mass)==qty
    print('Verified',len(tables),'tables',len(rows),'rows')
def replay(src):
    import occupancy, challenge, fixture, screen, containment, ledger, layout, hermes, outer, arms
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        common=screen.evaluate(src,d);screen.alternative(src,d,common);screen.processes(src,d)
        ledger.make(src,d);layout.run(d);containment.bound(d)
        fixture.main(src,d);challenge.side(src,d);challenge.holds(src,d);occupancy.analyze(src,d)
        hermes.run(src,d);outer.run(src,d);arms.run(src,d)
        audit(d)
        for t in sorted((base/'results').glob('*.csv')):
            original=read(t.read_bytes());other=read((d/t.name).read_bytes())
            for x,y in zip(original,other,strict=True):
                assert x.keys()==y.keys()
                for k,a in x.items():
                    if a!=y[k]:
                        assert k in ['overlap_mm3','intersect_mm3','interference_mm3','projected_mm2','mm3'] and abs(float(a)-float(y[k]))<1e-4,(t.name,k,a,y[k])
        print("All CSV replays agree")
def cad(d):
    import cadquery as cq
    gauges=cq.importers.importStep(str(d/'service-gauge.step')).val().Solids()
    assert len(gauges)==13
    for r,s in zip(read((d/'jig.csv').read_bytes()),gauges,strict=True):
        assert s.isValid() and abs(float(r['mm3'])-s.Volume())<.01
    print('13 valid STEP gauges')
if __name__=='__main__':
    base=Path(__file__).resolve().parent
    audit(base/'results')
    if '--cad' in sys.argv or '--replay'in sys.argv:cad(base/'results')
    if '--ee43'in sys.argv:
        file=Path(sys.argv[sys.argv.index('--ee43')+1])
        assert sha256(file.read_bytes()).hexdigest()=='ff3777b0500dd7bb2b40d995f6ae8af771b0be5f62dca42b52302f97fc488cce'
        with zipfile.ZipFile(file)as z:
            q=read(z.read('hardware/electrical/ee43/results/l21-hermes.csv'))
            t=read(z.read('hardware/electrical/ee43/results/l21-thermal.csv'))
        a=[r for r in read((base/'results/hermes.csv').read_bytes())if r['head']=='L21']
        assert len(a)==len(q)==84
        for r in a:
            s=next(u for u in q if u['pack']==r['pack'] and all(float(r[j])==float(u[k]) for j,k in zip(['z_mm','unallocated_kg','carried_kg','additional_control_kg'],['pack_z_mm','other_kg','load_kg','incremental_control_kg'])))
            assert all(abs(float(r[j])-float(s[k]))<.00001 for j,k in zip(['total_kg','high_kgm','max_base_z','z_high'],['gross_kg','upper_moment_high_kgm','maximum_bare_z','z_if103_mm']))
        print('84 EE43 substitutions agree', [r['N60_B60_margin_Wh']for r in t if r['duty']=='active'and float(r['within_existing_W'])==0])
    if '--replay'in sys.argv:replay(Path(sys.argv[sys.argv.index('--replay')+1]))

