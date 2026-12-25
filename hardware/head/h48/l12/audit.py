"""Check offline release holds, priced deltas and nominal CAD screen results."""
from ledger import *
import sys,zipfile,subprocess
if not __debug__:raise RuntimeError('Assertions required')
def table(k,n):
    t=rows(R/(k+'.csv'))
    assert len(t)==n,(k,len(t))
    return t
def minimum(t,k):return min(float(x[k])for x in t)
def check():
    for z,c,n in [('stays','stays',28),('mounts','register',150),('yaw','yaw',21)]:
        with zipfile.ZipFile(R/(z+'.zip'))as f:
            assert f.testzip() is None
            assert [r['id']for r in table(c,n)]==f.read('parts.txt').decode().splitlines()
    old=[k for r in table('stays',28)for k in r['drop'].split('|')]
    assert len(old)==len(set(old))==56
    assert sum(bool(v['replaces']) for v in table('register',150))==7
    assert abs(float(table('mass',4)[-1]['total_g'])-5282.209618)<1e-4
    assert sum(int(r['hits'])for r in table('fit',92)if r['stage']=='body')==0
    t=table('access',736)
    for k,n,l in [('L_handle_stage',240,0),('L_handle_final',208,190),('seat_shift_0.1',32,32),('straight_stage',24,5)]:
        a=[r for r in t if r['check']==k]
        assert len(a)==n and sum(int(v['hits'])>0 for v in a)==l
    table('access_threads',72)
    table('access_pressure',96)
    table('beam',50)
    assert not any(float(q['fraction'])==1 for q in table('root',120)if q['angle']=='22.5')
    assert sum(int(q['hits'])>0 for q in table('yaw_fit',21))==9
    assert all(not int(q['hits'])for q in table('pods',249))
    assert all(not q['hits']for q in table('fleet',28))
    b=table('body',182)
    assert sum(int(q['pairs'])for q in b)==43680 and all(not int(q['hits'])for q in b)
    t=table('floor',60)
    assert sum(int(q['rays'])for q in t)==5800 and not sum(int(q['hits'])for q in t)
    assert [int(q['stress9'])for q in table('near',12)if q['radius']=='290']==[22,30]
    assert [int(q['gaps'])for q in table('seams',12)if q['R']=='300']==[0]*6
    assert [q['stress_deg']for q in rows(R/'witness.csv')if q['R']=='300'and q['inset']=='0'and abs(float(q['bearing']))==6.35]==['7.686772']*2
    assert [q['overlap']for q in table('patch',24)if q['pitch']=='40'and q['challenge']=='1']==['11.10586','3.71864','-3.71702']
    assert [q['rear']for q in table('stop',120)if q['pitch']=='40'and q['speed']=='0.1'and q['braking']=='0.35'and q['delay_ms']=='160']==['41.14373']
    for t in [table('draw',35),table('cover',11),table('caster',4)]:
        assert minimum(t,'gap')>2.75 and not any(q.get('hits') for q in t)
    assert 79.18<minimum(table('draw',35),'hardware_gap')<79.19
    assert all(v['status']=='Hold'for v in rows(D/'survey-delta.csv'))
    assert len(rows(D/'survey-delta.csv'))==4
    if len(sys.argv)>1:
        canonical=rows(Path(sys.argv[1]))
        assert len(canonical)==712 and list(canonical[0])==list(rows(D/'survey-delta.csv')[0])
        assert {'SENS-06','SENS-07','E-DOWN','E-NEAR'}<=set(r['line_id']for r in canonical)
    for file in ['process.py','parked.py']:
        subprocess.run([sys.executable,'-B',str(D/'cost'/file)],check=True)
    print('L12 checks passed. Negative tests and release holds retained.')
if __name__=='__main__':check()
