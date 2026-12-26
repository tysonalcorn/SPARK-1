from body import *
import hashlib
def sha(d):return hashlib.sha256(d).hexdigest()
def csvs(d):return list(csv.DictReader(io.StringIO(d.decode('utf-8-sig'))))
def verify(k,digest,mname,mdigest):
 d=Path('inputs/SPARK-1-'+k+'-review.zip').read_bytes()
 f=Path('inputs/SPARK-1-'+k+'-'+mname+'.csv').read_bytes()
 assert sha(f)==mdigest and sha(d)==digest
 z=zipfile.ZipFile(io.BytesIO(d));assert z.testzip()==None
 meta=csvs(f);assert set(z.namelist())=={r['path']for r in meta} and len(meta)==len(z.namelist())
 rows=[];total=0
 for r in meta:
  n=r['path'];b=z.read(n)
  assert int(r['bytes'])==len(b)and r['sha256']==sha(b)
  nr=''
  if n.endswith('.csv'):
   data=csvs(b)
   nr=len(data)
   total+=nr
   if data and 'release' in data[0]:assert all(t['release']=='0'for t in data),n
  if n.endswith('.zip'):assert not zipfile.ZipFile(io.BytesIO(b)).testzip()
  rows.append(dict(file=n,bytes=len(b),sha256=sha(b),data_rows=nr))
 print(k,digest,len(rows),'members',sum(r['data_rows']!=''for r in rows),'csv',total,'rows')
 put(k+'-audit',rows)
 return z
if __name__=='__main__':
 s=verify('S44','5b68234932cc2e390193e97f962005e94a8d71c871726e8f0b0200230c398dc6','manifest','d5bb337a8b3ac715f5306c1d0512b2af33335c84d8430335395e0e9f4a7e9b3d')
 g=verify('G44','c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a','FILES','81eed3f1d422cdcf05de348ea5210e8eab5c6dec6f175e81cb9bdb1b09db63ac')
 for q in ['joint.zip','finish.zip']:
  assert s.read('studies/s44/results/'+q)==L.read(q)
  print('S44 and L22 identical',q,sha(L.read(q)))
 T=lambda n:csvs(s.read('studies/s44/'+n+'.csv'))
 x=T('results/L22-index');vis=T('results/L22-visibility')
 print('Visibility exceptions',sorted(set(r['id']for r in x)-set(r['root']for r in vis)))
 print('Additional face records',sorted(set(r['root']for r in vis)-set(r['id']for r in x)))
 assert len(x)==1980
 x=[r for r in x if r['group']!='lead']
 assert len(x)==1964
 labels=[(float(r['bounds'].split()[-1]),r['id'])for r in x]
 print('Highest parts',sorted(labels,reverse=True)[:6])
 j=parts('joint');assert set(j)=={r['id']for r in x}
 plates=T('slice/plates')
 print('Plate jobs, total g, seconds, narrowest brim edge mm',len(plates),sum(float(r['total_g'])for r in plates),sum(int(r['seconds'])for r in plates),min(float(r['edge_after_half_mm'])for r in plates))
 for r in plates:
  n=r['id']
  pad=min([v if a<2 else 256-v for a,v in enumerate(map(float,r['xy_minmax_mm'].split()))])-.5
  assert abs(pad-float(r['edge_after_half_mm']))<1e-4
  print(n,'CAD minus mesh mm3',j[n].Volume()-float(r['volume_mm3']),'net gap mm',pad)
 pairs=[r for r in T('results/access') if r['case'].startswith('Roll')]
 for r in pairs:
  k=r['item'];station=int(r['case'].split('X')[-1]);mate='cowl_1' if k=='cowl_-1'else'cowl_-1'
  q=j[k].rotate((0,0,303),(1,0,303),.65).translate((station,0,0)).intersect(j[mate])
  V=sum(t.Volume()for t in q.Solids())
  assert abs(V-float(r['worst_mm3']))<.001
  print('0.65 degree roll mm3',k,station,V)
 print('Roll conflicts',sum(int(r['blocked'])for r in pairs),len(pairs))
 print('Head addition budget grams',1000*(float(tab('trade')[0]['kg'])-3.5)-sum(float(r['g'])for r in tab('centres')))
