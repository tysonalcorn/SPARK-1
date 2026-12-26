"""Verify the saved R45 receipt and R46 inputs. Run from the review root."""
import csv, io, hashlib, zipfile
from pathlib import Path
from collections import Counter
sources = {
'R45':('SPARK-1-R45-research.zip','91dd03e2e49422ebf14adbdee5bce14014e7600036c7173ffae282046f32991b'),
'S42':('SPARK-1-S42-review.zip','83417a844a1e21a5525c969d9f52fba3e39832790b431cb9ebde1483e5ed5305'),
'G42':('SPARK-1-G42-frozen.zip','1e492d9f4a2bb7ecded0f22fd6a6378bd213953f1cfb4bf8844682251a66c789'),
'EE42':('SPARK-1-EE42-review.zip','37cb1b9b12420a995cb400ea2a522e9114ff5bc767fb36fd2f67aa19cf8d4a8a'),
'L20':('SPARK-1-L20-review.zip','0de991e3a5cac46e53a57416b94554a4f6b4e0521c21e22ebd2f90ce52ba5878')}
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def h(b):return hashlib.sha256(b).hexdigest()
def write(name,rows):
 with open(name,'w',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
def gitree(d):
 files={};folders={}
 for p,sha in d.items():
  n,sep,t=p.partition('/')
  if sep:folders.setdefault(n,{})[t]=sha
  else:files[n]='100644 '+n,sha
 for folder,children in folders.items():files[folder+'/']='40000 '+folder,gitree(children)
 b=b''.join(files[k][0].encode()+b'\0'+bytes.fromhex(files[k][1])for k in sorted(files))
 return hashlib.sha1(b'tree '+str(len(b)).encode()+b'\0'+b).hexdigest()
def get(key):
 name,sha=sources[key];b=(Path('inputs')/name).read_bytes()
 assert h(b)==sha
 return zipfile.ZipFile(io.BytesIO(b))
def table(key,n):
 return rows(get(key).read({'G42':'studies/g42/results/','S42':'studies/s42/results/','EE42':'hardware/electrical/ee42/data/','L20':''}[key]+n+'.csv'))
if __name__=='__main__':
 ref=get('R45')
 receipt=rows(Path('remote.csv').read_bytes())
 blobs={r['path']:r['blob']for r in receipt}
 assert len(receipt)==len(blobs)==326 and blobs=={r['path']:r['blob']for r in rows(ref.read('tree.csv'))}
 assert gitree(blobs)=='530ce1a7ae57d82892543114cc39e1853bc69f11'
 print('R45',len(blobs),'remote IDs at eb71c6e28cead6dc743a9f61861e82b07802c733',gitree(blobs))
 ledger=[['source','name','bytes','sha256','members','tables','records','release_rows']];members=[['source','path','bytes','sha256']]
 for k,(name,sha) in sources.items():
  f=get(k);a=b=c=0
  assert f.testzip()is None and len(f.namelist())==len(set(n.casefold()for n in f.namelist()))
  for n in f.namelist():
   data=f.read(n)
   if k!='R45':members.append([k,n,len(data),h(data)])
   if n.endswith('.csv'):
    x=rows(data);a+=1;b+=len(x)
    if x and 'release'in x[0]:
     assert all(r['release']=='0'for r in x),(k,n);c+=len(x)
  ledger.append([k,name,(Path('inputs')/name).stat().st_size,sha,len(f.filelist),a,b,c])
  print(k,len(f.filelist),'entries',a,'tables',b,'total records',c,'explicit release zeros')
 s=get('S42')
 prior=[r for r in rows(ref.read('members.csv'))if r['source']=='S41']
 assert len(prior)==122 and all(h(s.read(r['input_path']))==r['sha256']for r in prior)
 cross=rows(get('G42').read('studies/g42/inputs.csv'))
 assert len(cross)==9 and all(h(s.read(r['path']))==r['sha256'] for r in cross)
 print('S42 preserved all 122 S41 sources and added 56. All nine G42 inputs matched.')
 write('sources.csv',ledger);write('members.csv',members)
