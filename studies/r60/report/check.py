"""Offline regression, only selected input tables are required. No hardware communication."""
import csv,hashlib,io,pathlib,sys,subprocess
if not __debug__:raise RuntimeError('Assertions required')
base=pathlib.Path(__file__).resolve().parents[1]
def load(name):return list(csv.DictReader((base/name).open()))
expected=load('scope.csv')
for item in expected:
    k=item['exact_copy']
    if k:
        b=(base/k).read_bytes()
        assert len(b)==int(item['bytes']) and hashlib.sha256(b).hexdigest()==item['sha256'],k
def run(name,args):
    return subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=base)
s='S55/studies/s55'
g='G57/studies/g57'
e='EE58/hardware/electrical/ee58/tables'
o=s+'/out'
r=g+'/results'
jobs={'head60':['L36'],'yaw60':['L36'],'tilt60':[e],'tire60':[g],'reaction60':[r,'report/single60.csv'],'brake60':[s+'/brake'],'rf60':[r],'route60':[s,r],'mass60':[o,r,e,'L36'],'service60':[o,'L36'],'energy60':[e]}
for key,args in jobs.items():
    current=run(key,args)
    goal=(base/'report'/(key+'.txt')).read_bytes()
    assert current==goal,key
    print(key,'matched')
print('Exact included files',sum(bool(r['exact_copy'])for r in expected),'offline numerical replays',len(jobs),'all physical work held')

