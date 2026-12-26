from pathlib import Path
import zipfile,hashlib,csv
root=Path('../SPARK-1-L24-review')
S=Path('../S46-QA/studies/s46/results/S46-full.zip')
P=root/'SPARK-1-L24-review.zip'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P)=='a73fca1ec8e82d836b8e1b8a1d322f4b5fe50d1e98f7102de4f124d52d7a08ce'
assert sha(S)=='70772036e3aba338971540f8f2e038910d70fc0bcb636e705dd1d5c0b4af9fc8'
refs=[]
def rec(p,b,d):
 Path(p).write_bytes(b)
 refs.append([p,d,hashlib.sha256(b).hexdigest()])
with zipfile.ZipFile(P)as z:
 for n in ['core.py','neck.py','shield.py','rotary.brep','rotary.txt','rear.brep','rear.txt','L23-profiles.csv','slice.py','core24.zip','table-mass.csv','bench.zip','joint.zip','centres.csv','route24.brep','route24.txt','L23-allowance.csv','L21-mass.csv','L23-eye.csv','shield.zip']:
    rec(n if n in ('core.py','neck.py','rotary.brep','rotary.txt','rear.brep','rear.txt','L23-profiles.csv','L23-allowance.csv','L21-mass.csv','L23-eye.csv')else'L24-'+n,z.read(n),'L24')
rec('S46.zip',S.read_bytes(),'S46 full')
for n in ('decision','joined-ids'):rec('S46-'+n+'.csv',Path('../S46-QA/ledger/'+n+'.csv').read_bytes(),'S46')
G=Path('../SPARK-G46-QA/SPARK-1-G46-frozen.zip')
assert sha(G)=='58b40cb753494d4b8cce69b0f10ccc24ce212d967f26e827e07586203b6ed4b3'
with zipfile.ZipFile(G) as z:assert z.read(next(t for t in z.namelist()if t.endswith('/S46-full.zip')))==S.read_bytes()
E=Path('../EE47-review/SPARK-1-EE47-review.zip')
assert sha(E)=='cb3734baf25949587e046c03c0b27e0b5b336dd5626fc36b0fca8c5243dd5e6a'
with zipfile.ZipFile(E)as z:
 for k in ['phase','ledger','contactors','legs','D_energy','D_totals']:
    f='EE-'+k+'.csv';b=z.read(next(t for t in z.namelist()if t.endswith('/'+k+'.csv')))
    assert b==Path(f).read_bytes();rec(f,b,'EE47')
with open('inputs.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['file','source','sha256']);w.writerows(refs)
