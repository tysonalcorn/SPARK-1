from pathlib import Path
import csv,zipfile,io,hashlib,subprocess
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf8'))))
def zread(b):return zipfile.ZipFile(io.BytesIO(b))
def compute(entries):
 data={};groups={}
 for n,h in entries:
  k,slash,rest=n.partition('/')
  if slash:groups.setdefault(k,[]).append((rest,h))
  else:data[k]=b'100644 '+k.encode()+b'\0'+bytes.fromhex(h)
 for k,group in groups.items():data[k+'/']=b'40000 '+k.encode()+b'\0'+bytes.fromhex(compute(group))
 raw=b''.join(data[k] for k in sorted(data))
 return hashlib.sha1(b'tree '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def get(name,key):
 b=(Path('inputs')/name).read_bytes()
 assert sha(b)==key,name
 return b
s=get('SPARK-1-S41-review.zip','39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91')
z=zread(s)
def data(k,base='s41'):return z.read('studies/'+base+'/'+k)
def tr(k):return rows(data('results/'+k+'.csv'))
if __name__=='__main__':
 r=zread(get('SPARK-1-R44-research.zip','6a418b40c0e7d51cf2734ac8c9e9345f48adae76e3f188932c695fe1a32751d8'))
 expected={v['path']:v['blob']for v in rows(r.read('tree.csv'))}
 records=rows(Path('remote.csv').read_bytes())
 actual={v['path']:v['remote_blob']for v in records}
 assert len(actual)==len(records)==159 and actual==expected
 t=compute(list(actual.items()))
 assert t=='d6cc03686236ac61e588e3074e41d3bb3ba7deba'==r.read('tree.git').decode().strip()
 print('Remote R44 IDs',len(records),'paths match, Git tree',t)
 m=rows(get('SPARK-1-S41-manifest.csv','f0020eed17bfaf692995d5a9bfa322b8b5c63f9731b99c39e9b1e1c435ce5146'))
 assert {x['path']for x in m}==set(z.namelist()) and len(m)==len(z.namelist())==122
 for v in m:
  b=z.read(v['path'])
  assert len(b)==int(v['bytes']) and sha(b)==v['sha256'] and v['release']=='0'
 a=rows(r.read('payload/studies/r44/S40-files.csv'))
 assert len(a)==71 and all(sha(z.read(v['path']))==v['sha256']for v in a)
 print(len(m),'S41 records verified,',len(a),'preserved from S40')
 from fitz import open as pdf
 b=data('S41-review.pdf')
 f=get('SPARK-1-S41-illustrated.pdf','f57271a7b0edce2f4256977f34d6e1822d78da570c1d8e6310c6349895285dea')
 assert sha(b)=='95bbe15a28adba0e724e87b5f6e786b43ec1ec1b226ddf6cbd5ebe1fc872e2b5' and f.startswith(b)
 x,y=[pdf(stream=v,filetype='pdf')for v in (b,f)]
 assert len(x)==len(y)==5 and all(p.get_text()==q.get_text() and p.get_pixmap().digest==q.get_pixmap().digest for p,q in zip(x,y))
 print('Standalone PDF adds',len(f)-len(b),'bytes, all five pages text and default raster identical')
