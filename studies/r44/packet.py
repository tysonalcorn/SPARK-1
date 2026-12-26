"""R44. Read the recovered S40 supplement."""
from pathlib import Path
import hashlib,csv,io,zipfile,math
from collections import Counter
from decimal import Decimal as D
def digest(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def csvbytes(data):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerows(data)
 return s.getvalue().encode()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode())))
def unpack(b):return zipfile.ZipFile(io.BytesIO(b))
def tab(name,old=False):return rows(z.read(('studies/s39/' if old else 'studies/s39-kit/')+'results/'+name+'.csv'))
def mesh(row):
 key='s39-kit/results/'+('sections'if row['id'].startswith('section')else'upright') if row['up']=='+Z'else's39/results/skin'
 b=unpack(z.read('studies/'+key+'.zip')).read(row['id']+'.stl')
 assert digest(b)==row['mesh_sha256']
 return b
data=Path('inputs/SPARK-1-S40-review.zip').read_bytes()
assert digest(data)=='ebd70ec304605c3375ce41aead01f885956cc0ba5fba8caa0bc8e0a9f45c440f'
z=unpack(data)
manifest='studies/s39-kit/manifest.csv'
inventory=rows(z.read(manifest))
meta={r['path']:r for r in inventory if r['kind']=='FILE'}
assert len(meta)==70 and set(meta)|{manifest}==set(z.namelist()) and len(z.infolist())==71
assert all(r['release']=='0'for r in inventory)
for n,r in meta.items():
 assert str(len(z.read(n)))==r['qty'] and digest(z.read(n))==r['sha256']
def index(names):
 return csvbytes([['path','bytes','sha256','blob']]+[[n,len(z.read(n)),digest(z.read(n)),blob(z.read(n))] for n in sorted(names)])
s39=index(n for n in meta if n.startswith('studies/s39/'))
assert digest(s39)=='86fee634f08cf3416d4b37ca85c0c912b9e0d5f8e61e0772ce6d7bce3624e48d'
if __name__=='__main__':
 print('archive',digest(data),'S39 exact inventory',digest(s39))
 Path('S39-files.csv').write_bytes(s39);Path('S40-files.csv').write_bytes(index(z.namelist()))
 print('S40',len(z.namelist()),'manifest rows',Counter(r['kind']for r in inventory))
 print('S40 kit manifest sha',digest(z.read(manifest)))
 print('distinct meshes',len({digest(mesh(r)) for r in tab('plates')}))
 assert len(rows(z.read('BOM.csv')))==712
 print('fixture references',sum(D(r['add_USD_ref']) for r in inventory if r['add_USD_ref']))
