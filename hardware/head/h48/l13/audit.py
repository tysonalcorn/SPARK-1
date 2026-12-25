"""Offline register and BREP integrity checks. No physical testing."""
from pathlib import Path
import csv,zipfile,math
from collections import Counter
from decimal import Decimal as D
if not __debug__:raise RuntimeError('Keep assertions on')
def table(k):
    with Path(k+'.csv').open()as fp:return list(csv.DictReader(fp))
def take(k):return table('results/'+k)
def near(a,b,t=.0001):assert abs(a-b)<t,(a,b)
out=take('old');incoming=take('new');edit=take('seats')
old={r['id']:r for r in out}
retained={k for k,v in old.items()if v['action']!='remove'}
new={r['id']:r for r in incoming}
assert (len(old),len(retained),len(new),len(edit))==(823,671,74,8)
assert all(r['id']in retained for r in edit)
assert len(retained|new.keys())==745 and 2233-152-6+74==2149
for key,n in [('H9_GV_led_',56),('H9_Halo_LED_',24),('H12_M3_',16),('H9_skin_nut_',16)]:
    assert sum(k.startswith(key)for k in retained)==n
assert {'H9_IR_privacy_disc','H9_IR_UB0234_OV2710','H9_GL_guard_PC','H9_GV_EL_FS0403_FB','H9_GV_AZ_FS0403_FB','H9_Flexible_antenna_stem','J2_EM022_body','B2_lock_-1','DV_pitch_ST3215'}<=retained
m_before=sum(float(r['g'])for r in out)
m_after=sum(float(old[k]['g'])for k in retained)+sum(float(r['g'])for r in incoming)+sum(float(r['g_delta'])for r in edit)
near(m_before,5282.20962)
near(m_after,6312.2067)
near(m_after,sum(float(r['mass_g'])for r in take('groups')))
for k,names in [('core',list(new)),('tools',[r['id']for r in take('paths')if r['stage']!='late']),('seats',[r['id']for r in edit]),('trial',[r['id']for r in take('trial')])]:
    with zipfile.ZipFile('results/'+k+'.zip')as z:
        assert z.testzip()is None and sorted(z.read('parts.txt').decode().splitlines())==sorted(names)
        assert z.read('parts.brep').startswith(b'DBRep_DrawableShape') or b'CASCADE Topology' in z.read('parts.brep')[:100]
for key,n in [('installed',74),('internal',74),('zones',6),('vertical',16)]:
    a=take(key)
    assert len(a)==n and all(r['hits']=='0'for r in a),key
assert all(r['watertight']==r['winding']=='1' for r in take('trial')) and len(take('trial'))==6
assert len(take('lands'))==8 and all(r['annulus_mm2']==r['bearing_mm2'] for r in take('lands'))
assert len(take('inserts'))==16 and all(not r['pre_hits']and not r['final_hits']and r['extended'] and r['valid']=='1'and float(r['detached_mm3'])==0 for r in take('inserts'))
assert len(take('sequence'))==135
assert {r['id']for r in take('sequence')if r['hits']!='0'}=={'socket_0','socket_2'}
assert all(r['stage']=='handle'for r in take('sequence')if r['hits']!='0')
assert len(take('paths'))==76 and Counter(r['stage']for r in take('paths')if r['hits']!='0')=={'late':24}
assert len(take('skins'))==44 and sum(r['hits']!='0'for r in take('skins'))==4
assert len(take('triggers'))==1080 and Counter(r['profile']for r in take('triggers')if r['hits']!='0')=={'low':84,'fold':68}
assert min(float(r['remaining'])for r in take('radial'))==6
assert len(take('pressure'))==72
edge=[r for r in take('pressure')if r['model']=='placed'and r['beta']=='1'and r['preload_N']=='1500']
assert sum(int(r['negative_cases'])for r in edge)==629
near(min(float(r['min_edge_MPa'])for r in edge),-5.1165)
near(float(take('load')[-1]['axial']),121.55994)
assert sum(D(r['extended_usd'])for r in table('quotes/fasteners'))==D('11.96')
assert sum(D(r['list_usd'])for r in table('cost/drive'))==D('209.56')
assert sum(D(r['carried_group_usd'])for r in table('cost/shared'))==D('307.2629')
assert sum(int(r['count'])for r in table('delta')if r['action']=='Review')==74
assert [r['partial_usd'] for r in table('cost/compare')]==['6155.44','7383.44','8358.46']
print('Verified counts, CAD indexes, failures and price bridge. Head proxy g',round(m_after,4),'increase',round(m_after-m_before,4))
