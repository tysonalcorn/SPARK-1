"""Verify saved archive identities. Run from the review folder."""
from verify import *
from collections import Counter
root=Path('inputs')
source={
'S41':('SPARK-1-S41-review.zip','39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91','SPARK-1-S41-manifest.csv','f0020eed17bfaf692995d5a9bfa322b8b5c63f9731b99c39e9b1e1c435ce5146','path'),
'G41':('SPARK-1-G41-frozen.zip','945a8d8f1d6f1f5208367fa0bce4766e393c8aa8fc7ced64d73f604b588e0078','SPARK-1-G41-FILES.csv','9eb3cabd0348045e19f46f8cc7653d00b4fa9d559f01b31bf94cb28282ac3953','path'),
'EE41':('EE41-candidate.zip','3e407c2a73d9e660bb6a7550ecae8698f26fd1b0e7f50395e1c0fa231f312c1c','EE41-FILES.csv','7a6b3173100070c917d9bfdd8da006c12f0a094c460880252e78a20610e1279e','relative_path'),
'L19':('SPARK-1-L19-review.zip','7b281afe966d7d966584a2f0bd09af999d00729c67052f0a3aa4a8eab754969f','SPARK-1-L19-FILES.csv','0881410595e20057a6c2a8424c97cf8e511b3ef6de7b603c9b0bcf339774bd55','file')}
def g(k):return arch['G41'].read('studies/g41/'+k)
def gt(k):return rows(g('results/'+k+'.csv'))
arch={k:zread(get(n,h)) for k,(n,h,*_) in source.items()}
l=arch['L19'].read
if __name__=='__main__':
 manifest=[['source','name','bytes','sha256','archive_count','csv_count','csv_rows']]
 for k,(n,h,m,mh,key)in source.items():
  a=arch[k]
  names=a.namelist()
  index=rows(get(m,mh))
  assert len(names)==len(index)==len(set(names))and a.testzip()==None
  for v in index:
   b=a.read(v[key])
   assert len(b)==int(v['bytes']) and sha(b)==v['sha256'] and v.get('release','0')=='0'
  cc=[len(rows(a.read(t)))for t in names if t.endswith('.csv')]
  print(k,n,len(names),len(cc),sum(cc))
  manifest.append([k,n,(root/n).stat().st_size,h,len(names),len(cc),sum(cc)])
  manifest.append([k,m,(root/m).stat().st_size,mh,'','',''])
 for n in ['tower.csv','tower.zip']:
  assert data('results/'+n)==l('peers/'+n)
 for n in ['Cradle.csv','Cradle.zip']:
  assert l('peers/'+n)==g('results/'+n)
 for r in tr('peer-inputs'):
  if r['source']=='S41':continue
  n=r['file'];b=l('peers/'+n) if r['source']=='G41'else l(n)
  assert sha(b)==r['sha256']
  target=root/'peers'/n
  target.parent.mkdir(exist_ok=True)
  if target.exists():assert target.read_bytes()==b
  else:target.write_bytes(b)
 for n in ['SPARK-1-R44-research.zip','SPARK-1-R44-independent.zip','SPARK-1-S41-illustrated.pdf']:
  b=(root/n).read_bytes()
  manifest.append(['prior or ancillary',n,len(b),sha(b),'','',''])
 with open('inputs.csv','w')as f:csv.writer(f,lineterminator='\n').writerows(manifest)
 print('S41/G41/L19 same tower and Cradle exports. Pinned peers ready.')
