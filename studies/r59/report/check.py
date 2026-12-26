"""Offline regression only. No hardware interaction, site data or source archive required."""
import csv,hashlib,io,pathlib,sys,subprocess
if not __debug__:raise RuntimeError('Assertions required')
base=pathlib.Path(__file__).resolve().parents[1]
def load(name):
    return list(csv.DictReader((base/name).open()))
expected=load('scope.csv')
for item in expected:
    k=item['exact_copy']
    if k:
        b=(base/k).read_bytes()
        assert len(b)==int(item['bytes']) and hashlib.sha256(b).hexdigest()==item['sha256'],k
def run(name,args):
    return subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=base)
s='S54/studies/s54/out'
g='G56/studies/g56/results'
jobs={'later59':[],'elevator':[],'clearance':[s],'trailing':[s],'idle':[s,g],'pair59':[s],'ledger59':[],'load59':[s],'yaw59':['L34'],'mission59':['EE57/hardware/electrical/ee57/tables','L34'],'vendor59':['EE56/hardware/electrical/ee56/tables']}
for key,args in jobs.items():
    suffix='.csv' if key=='elevator'else '.txt'
    current=run(key,args)
    goal=(base/'report'/(key+suffix)).read_bytes()
    assert current==goal,key
    print(key,'matched')
r=list(csv.DictReader(io.StringIO(run('routes',[]).decode())))
assert len(r)==182 and all(i['status']=='UNAVAILABLE' and i['release']=='0'for i in r)
for tag,n in [('base staffed',7),('mobile staffed',3)]:
    a=[i for i in r if i['plan']==tag]
    assert all(sum(i['action']==act for i in a)==n for act in ('ordinary_call_and_board','ordinary_floor_button_and_exit'))
    assert len(set(i['room']for i in a if i['action']=='authorized_survey'))==24
print('No route released. Separate full-input checks are documented in REPLAY.md.')

