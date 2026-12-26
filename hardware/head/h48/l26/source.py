from pathlib import Path
import csv,hashlib,zipfile
def sha(d):return hashlib.sha256(d).hexdigest()
z=Path('../SPARK-1-L25-review/SPARK-1-L25-review.zip');assert sha(z.read_bytes())=='c9224718bc0c01d5d289600bf1af2fe98c289028e1e92da3034459105b56c1b5'
a=[]
def rec(n,p,data):
 Path(n).write_bytes(data);a.append([n,p,sha(data)])
with zipfile.ZipFile(z)as Z:
 assert Z.testzip()==None and len(Z.namelist())==111
 for n in 'core.py neck.py panels.zip capture.zip table.zip pickup.zip L23-eye.csv L24-table-mass.csv alternative.zip reference.zip lineage.csv S47-delta.csv capture-mass.csv panel-mass.csv EE-phase.csv EE-ledger.csv L23-allowance.csv plates.csv oriented.zip bench_skin.png'.split():
    rec(n,'L25',Z.read(n))
P=Path('../S47-QA');b=(P/'studies/s47/results/station.zip').read_bytes()
assert sha(b)=='184c4d9564b3ee2c7115490817a7ab06fb31b2762bebeecdec934b03ab9a967b'
rec('S47.zip','S47',b)
for name in ['ledger/occurrences','head/fit','ledger/poses','ledger/reserves']:rec('S47-'+name.split('/')[-1]+'.csv','S47',(P/(name+'.csv')).read_bytes())
P=Path('../EE48-review')
for n in ('legs','mission','peak_upper','source'):rec('EE48-'+n+'.csv','EE48',(P/('ee48/tables/'+n+'.csv')).read_bytes())
with zipfile.ZipFile(P/'EE48-stage-context.zip')as z:rec('stages.csv','EE48',z.read('stages.csv'))
with open('input.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['file','revision','sha256']);w.writerows(a)
