# SPDX-License-Identifier: MIT
"""Standalone frozen-candidate audit. Never controls hardware."""
import csv, sys, math
from pathlib import Path
root=Path(__file__).resolve().parent
p=Path(sys.argv[1])if len(sys.argv)>1 else root/'results'
def table(k):return list(csv.DictReader((p/(k+'.csv')).open()))
def positive(k,label):return [r for r in table(k)if r['label']==label and r['hit']=='1']
for f in list(p.glob('*.csv'))+[root/'input/adders.csv',root/'delta.csv']:
    assert all(r['release']=='0' and None not in r and None not in r.values()for r in csv.DictReader(f.open()))
assert len(table('overview'))==len({i['id'] for i in table('overview')})==1985
assert len(table('s44'))==1964
assert len(table('pod'))==50 and len(table('access'))==32
assert abs(sum(float(r['kg'])for r in table('support_mass'))-2.7095294)<1e-5
for label in ['new-drive','EE45-stow','EE45-case-out','EE45-case-pad2','growth-vs-body','tread-vs-rig']:
    assert not positive('fit',label)
for label in ('early','early_plug','fitted'):assert not positive('pairs',label)
assert len(positive('fit','late-access'))==10 and len(positive('fit','alternate-deck'))==204
assert len(set(r['key']for r in positive('fit','late-access')))==6
assert {r['other']for r in positive('fit','traction-pack')if r['key']=='14'}=={'D24_exclusion'}
assert len(positive('brake_fit','direct-face'))==55
assert len(table('sweep'))==108 and len(table('sweep_pairs'))==370
assert not any(int(r['hits'])for r in table('sweep'))
assert len(table('jaw_release'))==108 and all(float(r['mm3'])<1e-6 for r in table('jaw_release'))
assert len(table('reach'))==375
assert [sum(float(r[k])<0 for r in table('foundation'))for k in ('proof8_8','proof12_9')]==[20,5]
case=next(i for i in table('balance')if i['pose']=='park'and float(i['wheel'])==5 and float(i['bay'])==20)
assert abs(float(case['total'])-100.60821)<1e-4
assert 33.87<max(float(r['wheel_requested'])for r in table('corner'))<33.88
assert 194.67<next(float(r['factored_1deg'])for r in table('arrest')if r['task']=='tray'and float(r['kg'])==.25 and float(r['J'])==.85 and float(r['delay_s'])==.108 and float(r['initial'])==.25)<194.68
assert all((p/(k+'.png')).stat().st_size>50000 for k in ['G45','contact','foundation'])
assert len(table('guard_path'))==108 and any(int(q['hits'])for q in table('guard_path'))
assert len(table('upper_slot'))==50 and min(float(q['deltaZ'])for q in table('upper_slot'))==25
assert abs(float(table('collar_ledger')[0]['total'])-100.99047)<1e-5
assert sum(int(r['checked']) for r in table('collar_lift'))==592
assert not any(int(r['external_hits']) or int(r['group_seam_hits'])for r in table('collar_lift'))
assert len(table('seam'))==6
print('Checked inventory and negative controls. No physical release.')
