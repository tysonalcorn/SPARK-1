from base import *
import collections
def table(n):return read(O/(n+'.csv'))
for t in O.glob('*.csv'):
 a=read(t);assert a and all(q['release']=='0' and None not in q and None not in q.values()for q in a),t
b=read(P/'delta.csv');assert len(b)==25 and all(None not in q and None not in q.values()for q in b)
for q in b:
 if q['USD_each']not in ('included','TBD'):assert abs(float(q['USD_each'])*int(q['quantity'])-float(q['USD_reference']))<.01
assert len(rows('vehicle'))==2138
assert len(table('legs'))==2736 and len(table('mission'))==1008
for n,d in [('mission','1bec3ba744b00b680a03695ada722363e325c6eedf8b85d5c40925962a4c331c'),('legs','a97b298218d613608f3b0784a66d2e346f966f03fbdc384b0f17c8e363f01ec6'),('upper','6f67d345827d8d88b9d896546cdc5b5b1757263246f6332fbbf4344be81cdce5')]:
 assert hashlib.sha256((O/(n+'.csv')).read_bytes()).hexdigest()==d
for file,count in [('D49',22),('U49',7),('registration',11),('forkB',1)]:
 s=cq.importers.importStep(str(P/(file+'.step'))).val().Solids()
 assert len(s)==count and all(t.isValid()for t in s),(file,len(s))
 if file!='forkB':
    assert abs(sum(t.Volume()for t in s)-sum(float(q.get('mm3')or q.get('vol')or q['volume'])for q in table(file)))<.1
assert len(table('checks'))==144
for name in ['control_seated','bracket_self','bracket_full','driver_','lid_out_']:
 assert not sum(int(r['hits'])for r in table('checks') if r['case'].startswith(name))
for h,fail in [('0.25',5),('1.0',0)]:
 r=[q for q in table('checks')if q['case'].startswith("transfer_('revised'")and (', '+h+',')in q['case']]
 assert len(r)==16 and sum(int(q['hits'])>0 for q in r)==fail
assert sum(int(q['collisions'])for q in table('registered')if q['stage'].startswith('shim_'))==24
assert sum(int(q['AABB_clear'])for q in table('yaw_slots'))==0
q=table('queue')
end={};seen={}
for r in q:
 k=tuple(list(r.values())[:7])+(r['island'],)
 j=k+(r['kit'],)
 assert float(r['start'])>=seen.get(j,0)-1e-5
 if r['need_later']=='1':
    assert float(r['charging'])>=end.get(k,0)-1e-5
    end[k]=seen[j]=float(r['recharged'])
assert len(table('schedule'))==128
for r in table('schedule'):
 assert abs(float(r['elapsed'])-sum(float(r[i])for i in ['powered','parked','wait']))<.0001
assert len(table('obstructions'))==sum(int(q['collisions'])for q in table('legacy')+table('access'))
assert len(table('registration_hits'))==sum(int(q['collisions'])for q in table('registered'))
assert len(table('clashes'))==sum(int(q['hits'])for q in table('checks'))
print('verified',len(list(O.glob('*.csv'))),'tables',sum(len(read(t))for t in O.glob('*.csv')),'rows',len(b),'delta entries')
