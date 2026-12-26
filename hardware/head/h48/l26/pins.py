"""Pinned reference inputs from sibling review folders. Optional audit only, no outputs sent."""
from pathlib import Path
import zipfile,csv,hashlib
def sha(x):return hashlib.sha256(x).hexdigest()
c=[]
def cp(n,b,source):
 t=Path(n)
 if t.exists():assert t.read_bytes()==b,n
 else:t.write_bytes(b)
 c.append(dict(snapshot=source,file=n,sha256=sha(b),release=0))
def check(zp,d):
 b=Path(zp).read_bytes()
 assert sha(b)==d
 return zipfile.ZipFile(zp)
with check('../SPARK-1-L25-review/SPARK-1-L25-review.zip','c9224718bc0c01d5d289600bf1af2fe98c289028e1e92da3034459105b56c1b5')as z:
 for k in ['totals','thread','drift2','orders','probe','limits','access2']:cp('L25-'+k+'.csv',z.read(k+'.csv'),'L25')
with check('../EE48-review/SPARK-1-EE48-review.zip','47e443690fbf4b4bb3b1bf93bdedaec45ce0e0011642b6ffd0aaafae6e4b024c')as z:
 for k in ('legs','mission','peak_upper','source'):
    n=next(p for p in z.namelist()if p.endswith('tables/'+k+'.csv'));cp('EE48-'+k+'.csv',z.read(n),'EE48')
p=Path('../EE49-review/ee49/tables')
for k in ('mission','legs','upper'):cp('EE49-'+k+'.csv',(p/(k+'.csv')).read_bytes(),'EE49 local draft')
with open('pins.csv','w')as f:
 w=csv.DictWriter(f,c[0],lineterminator='\n');w.writeheader();w.writerows(c)
