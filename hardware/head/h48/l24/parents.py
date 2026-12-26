"""Validate exact external inputs and prove local slices. The outputs themselves replay offline."""
from pathlib import Path
import hashlib,zipfile,io,csv
def sha(a):return hashlib.sha256(a).hexdigest()
L=Path('../SPARK-1-L23-review/SPARK-1-L23-review.zip')
S=Path('../S45-QA/SPARK-1-S45-review.zip')
EE=Path('../EE46-review-public')
G=Path('../SPARK-G45-QA/SPARK-1-G45-frozen.zip')
A=[]
for name,p,d in [('L23',L,'8f179f7dfc2cd6c3b3b28d25509107801c27d863435cb094469953fda76aac39'),
 ('S45',S,'1001bca6d9ec6d71f0aad27d09a0d36cc2be63f5812d411d5cbbf3d59cc34851'),
 ('G45',G,'da3f706ebae9e1cf98c349aaa32c97afa5fd4eb3ab9d8dd4dc1f4633a0428136'),
 ('EE46',EE/'SPARK-1-EE46-review.zip','b8b26bab458fc028f82e3b27d27b244fb20979f540132eec37e2b8e796cb25ae')]:
 assert sha(p.read_bytes())==d,name
 A.append([name,p.name,d,0])
def same(k,data):
 assert Path(k).read_bytes()==data,k
 A.append(['original',k,sha(data),0])
with zipfile.ZipFile(L)as z:
 for n in ('neck.py','core.py','rear.brep','rear.txt','rotary.brep','rotary.txt','L21-mass.csv'):same(n,z.read(n))
 for n in ('draft.zip','bench.zip','centres.csv','mass.csv','allowance.csv','integration.csv','profiles.csv','eye.csv'):same('L23-'+n,z.read(n))
with zipfile.ZipFile(S)as z:
 q=z.read('studies/s45/results/joint.zip')
 assert sha(q)=='b62204d3262c0a17256b0520f5e95168b5c812062b4e3aaf031b062f19f9e0ad'
 A.append(['host','S45 joint',sha(q),0])
same('inputs-ledger.csv',(EE/'ee46/tables/ledger.csv').read_bytes())
ph=EE/'inputs/phase.csv'
assert sha(ph.read_bytes())=='e786d85ace11130db301f44e40a17152720040f3559e340dbc983f4f4d76e5bd'
d=lambda p:list(csv.DictReader(open(p)))
assert d('inputs-phase.csv')==[r for r in d(ph)if r['separate']=='0'and r['hold']in ('grade','future')]
assert d('inputs-change.csv')==d(EE/'ee46/tables/change.csv')[:3]
with open('parents.csv','w')as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['source','item','sha256','release']);w.writerows(A)
print('External evidence and embedded source checks',len(A))
