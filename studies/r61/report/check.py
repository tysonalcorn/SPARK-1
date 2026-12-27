"""Offline digital research only. No network, controls or hardware. Python 3.10+."""
import csv,hashlib,pathlib,sys,subprocess
if not __debug__:raise RuntimeError('Keep assertions enabled')
base=pathlib.Path(__file__).resolve().parents[1]
with (base/'scope.csv').open(encoding='utf8')as f:
    exact=[i for i in csv.DictReader(f) if i['exact_copy']]
for item in exact:
    k=item['exact_copy']
    b=(base/k).read_bytes()
    assert len(b)==int(item['bytes']) and hashlib.sha256(b).hexdigest()==item['sha256'],k
s='S56/studies/s56'
g='G58/studies/g58'
e='EE59/hardware/electrical/ee59/tables'
jobs={'head61':['L37'],'yaw61':['L37'],'fit61':[e],'power61':[e],'wheel61':[g],'stop61':[s+'/brakes'],'choice61':[s,g],'fixtures61':['L37',s,g],'ledger61':[s+'/out','L37'],'interface61':[s+'/out',e],'terrain61':[s+'/bounds/results.csv']}
for name,args in jobs.items():
    out=subprocess.check_output([sys.executable,'-B','report/'+name+'.py',*args],cwd=base).decode().splitlines()
    target=(base/'report'/(name+'.txt')).read_text().splitlines()
    if name=='wheel61':target=target[:next(i for i,k in enumerate(target)if k.endswith(' bridge.brep'))]
    assert target==out,(name,next(((i,j)for i,j in zip(target,out)if i!=j),[len(target),len(out)]))
    print(name,len(out),'lines reproduced')
print(len(exact),'pinned original inputs and',len(jobs),'offline studies. Optional CAD logs separate. No release.')

