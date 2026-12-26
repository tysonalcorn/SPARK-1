# SPDX-License-Identifier: MIT
"""Standalone geometric re-import and assertion pass for frozen results."""
from core import *
from collections import Counter
def data(k):
    return read((out/(k+'.csv')).read_bytes())
def test():
    for f in out.glob('*.csv'):
        a=data(f.stem)
        assert a and all(row['release']=='0' and None not in row and None not in row.values()for row in a)
    for k,n in [('motion',26),('dock',25),('near_elbow',163),('loads',8046),('contact',2592),('fixture_fit',256),('elbow',32),('reconcile',100)]:
        assert len(data(k))==n,(k,len(data(k)))
    positives=lambda k,field:sum(float(r[field])>1e-4 for r in data(k))
    assert positives('near_elbow','overlap')==positives('cheek_pairs','volume')==positives('shell','overlap')==0
    assert positives('dock_conflicts','volume')==positives('adapter','hits')==positives('fixture_contacts','mm3')==0
    assert sum(float(r['mm3'])for r in data('combined')if r['name']=='trim')<1e-6
    assert len(data('conflicts'))==15 and sum(int(t['hits']) for t in data('motion'))==15
    assert len([t for t in data('elbow_access')if t['stage']=='early'and t['hits']=='0'])==28
    assert len([t for t in data('elbow_access')if t['stage']=='closed'and t['hits']!='0'])==21
    assert sum(int(t['hits'])for t in data('revised') if t['name'].startswith('tray'))==0
    for f in [0,.15,.3,.5]:
        print(f,sum(int(t['clears'])for t in data('fixture_fit') if float(t['yaw'])==f))
    for k in [3,6.35]:
        s=[t for t in data('contact')if float(t['mu'])==.6 and float(t['lip'])==k]
        print('dry edge',k,sum(int(t['ordinary_screen'])for t in s),'/',len(s))
    for name,part,kg,ref in [('level','S',.25,29.8),('pull_down','E',0,16.367),('dock20','W',.085,7.101)]:
        r=next(t for t in data('task_peak') if t['estimate']=='adverse' and t['task']==name and t['joint']==part and float(t['kg'])==kg)
        assert abs(float(r['max_Nm'])-ref)<.002
    assert all(tuple(sorted([int(t['ideal_one_lost']),int(t['ordinary_screen'])])) in ((0,0),(0,1),(1,1))for t in data('contact'))
    assert len(data("upper"))==60 and all(t['considered']=='710'and t['hits']=='0' for t in data("upper"))
    assert len(data("integrated_mass"))==1200 and len(data("route"))==1296
    assert len(data("final_tasks"))==1098
    assert len(data("route_summary"))==8
    assert len([t for t in data('combined')if t['name']=='trim'])==200
    assert sum(1 for t in data('integrated_mass')if t['model']=='4WD' and t['berth']=='fixed_centre' and float(t['mass'])>110)==80
    assert (out/'G44.png').read_bytes()[:8]==bytes.fromhex("89504e470d0a1a0a")
    gauge=[]
    for f in sorted(out.glob('*.step')):
        k=f.stem
        orig=data(k)
        expected=sum(int(r['solids'])for r in orig)
        v=sum(float(r['mm3'])for r in orig)
        a=cq.Shape.importBrep(str(f.with_suffix('.brep'))).Solids()
        b=[s for p in cq.importers.importStep(str(f)).vals()for s in p.Solids()]
        assert len(a)==len(b)==expected,(k,len(a),len(b),expected)
        assert all(s.isValid()for s in a+b),k
        d1=abs(sum(s.Volume()for s in a)-v)
        d2=abs(sum(s.Volume()for s in b)-v)
        assert max(d1,d2)<max(1,v*1e-5),(k,d1,d2,v)
        print(k,len(a),d1,d2,flush=True)
        gauge.append(dict(name=k,entries=len(orig),solids=expected,mm3=v,error_brep=d1,error_step=d2))
    save('reimport',gauge)
    print('witness solids including repeats',sum(t['solids']for t in gauge))
    print('verified')
if __name__=='__main__':test()
