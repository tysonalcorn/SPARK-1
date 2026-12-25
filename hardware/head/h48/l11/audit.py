"""Offline release-hold audit. Run with assertions enabled."""
from pathlib import Path
from collections import Counter
import csv,zipfile,sys,hashlib
from decimal import Decimal
D=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Keep assertions enabled')
def read(name,n=None):
    with (D/(name+'.csv')).open()as fp:r=list(csv.DictReader(fp))
    if n is not None:assert len(r)==n,(name,len(r))
    return r
def sample(name,n=None):return read('results/'+name,n)
def pack(path):
    with zipfile.ZipFile(D/(path+'.zip'))as z:
        assert set(z.namelist())=={'parts.brep','parts.txt'} and z.testzip()is None
        return z.read('parts.txt').decode().splitlines()
assert pack('neck/fixture')==[r['id']for r in read('neck/register',34)]
assert pack('results/cap')==['cap_gauge']
reg=sample('register',102)
ids=pack('results/mounts')
assert ids==[r['id']for r in reg]==[r['id']for r in sample('ownership',102)]
prior={r['id']for r in sample('assembly',2131)}
removed={r['replaces']for r in reg if r['replaces']}
assert len(removed)==7 and removed<prior and not prior.intersection(ids) and len(prior-removed|set(ids))==2226
assert abs(sum(float(r['delta_g']or 0)for r in reg)+7.5-169.644)<.002
assert all(float(r['mm3'])<=.00001 for r in sample('interfaces'))
assert all(int(r['hits'])==0 for r in sample('fit',165))
assert all(int(r['clashes'])==0 for r in sample('stock',48))
assert min(float(r['min_gap'])for r in sample('caster',4))==9.8405
for mode,n in [('combined',93),('cover',116)]:
    assert all(int(r['count'])==int(r['release'])==0 for r in sample(mode,n))
draw=[r for r in sample('combined')if r['stage']=='draw bound']
assert len(draw)==35 and min(float(r['hardware_capped_200'])for r in draw)==87.0014
assert min(float(r['to_changes_capped_200'])for r in draw)==39.2283
assert [(r['id'],r['allowance'])for r in sample('boot',30)if r['stage']=='closed'and int(r['hits'])]==[('face_1','10'),('face_1','15'),('face_-1','15')]
assert all(int(r['hits'])==0 for r in sample('cap',31))
near={(int(r['radius']),int(r['inset'])):r for r in sample('near',12)}
assert len(sample('shadows'))==27 and max(float(r['stress_deg'])for r in sample('pole',113))<9
for inset,prior,remaining in [(0,113,32),(3,117,40)]:
    assert int(near[300,inset]['both_miss'])==prior
    assert int(near[290,inset]['stress9'])==remaining
    for rr in (300,310,325,350,400):assert int(near[rr,inset]['stress9'])==0
floor=sample('floor',24)
assert not sum(int(r['hits'])for r in floor)and sum(int(r['rays'])for r in floor)==2320
assert min(float(r['net_after_pose'])for r in floor)==41.293
assert len(sample('stop'))==24
cargo=sample('cargo',384)
for arm in ['fold','ready','low','high']:
    assert [int(r['hidden'])for r in cargo if r['plane']=='five'and r['height']=='70'and r['arm']==arm]==[33,41,22,10]
assert max(int(r['hidden'])for r in cargo if int(r['height'])<=50)==0
stereo=sample('stereo',128)
assert sorted(set(int(r['hidden'])for r in stereo))==[0,138,147]
bill=read('delta',9)
assert sum(Decimal(r['extended_price'])for r in bill if r['currency']=='USD')==Decimal('255.05')
assert sum(Decimal(r['extended_price'])for r in read('neck/BOM')if r['currency']=='USD')==Decimal('690.03')
assert sum(int(x['cad_records'])for x in read('home/overlap',279))==807
assert round(float(read('home/scenarios',6)[4]['partial_usd']),2)==8901.18
assert '68.2804'in (D.parent/'l10/procurement.md').read_text()
print('L11 digital checks matched. Powered, build and service release remain blocked.')
