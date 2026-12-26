"""Offline release-flag / archive / print and mass cross-checks."""
from s45 import *
from collections import Counter
import numpy as np
manifests=[]
sha=lambda b:hashlib.sha256(b).hexdigest()
p=P/'inputs'
inputs=list(csv.DictReader((P/'inputs.csv').open()))
assert len(inputs)==12
for item in inputs:
 data=(p/item['name']).read_bytes()
 assert sha(data)==item['sha256'] and len(data)==int(item['bytes'])
for k,file,idx in [('L23','review','FILES'),('S45','review','manifest'),('G45','frozen','FILES'),('EE46','review','FILES'),('EE46A','review','FILES')]:
 archive=f'SPARK-1-{k}-{file}.zip'
 z=zipfile.ZipFile(p/archive)
 assert not z.testzip()
 rows=list(csv.DictReader((p/f'SPARK-1-{k}-{idx}.csv').open()))
 keyed={(r.get('file')or r.get('path')):r for r in rows}
 assert set(keyed)==set(z.namelist()) and len(rows)==len(z.namelist())
 counts=[]
 for name,r in keyed.items():
  raw=z.read(name)
  assert sha(raw)==r['sha256'] and int(r['bytes'])==len(raw)
  n=''
  if name.endswith('.csv'):
   rr=table(name,z)
   if rr and 'release'in rr[0]:assert all(i['release']=='0'for i in rr)
   n=len(rr);counts.append(n)
  manifests.append([k,name,len(raw),sha(raw),n])
 print(k,len(rows),'entries',len(counts),'CSV',sum(counts),'data rows')
save('members.csv','package path bytes sha256 data_rows',manifests)
levels={}
for r in table('integration.csv'):
 if r['band']=='schedule':
  levels[(r['model'],r['pack'],r['pose'],r['load'],r['level'])]=[float(r[f])for f in ('kg','x','y','z')]
diff=[]
for r in t('results/guard-cases'):
 xyz=levels[(r['model'],r['pack'],r['pose'],r['load'],r['level'])]
 diff+= [abs(float(r[f])-n)for f,n in zip(('kg','x','y','z'),xyz)]
 if r['level']=='mid'and r['pose']=='park'and r['pack']=='B60'and r['load']=='common':print('B60 common',r['model'],r['kg'],r['z'])
print('S45-L23',len(levels),'scheduled cases, maximum absolute mass or centroid difference',max(diff))
assert len(levels)==360 and max(diff)<1e-6
print('L23 versus S45 exact model',s.read('studies/s45/collar/draft.zip')==l.read('draft.zip'))
print('G45/L23 comparison',table('studies/g45/results/collar_ledger.csv',g)[0])

# Use the alternate tray orientation rather than counting both tray jobs.
plate=t('print/plates')
printrows=[r for r in plate if r['id']!='trim_tray']+t('print/alt-plate')
assert len({r['id']for r in printrows})==9
seam=[]
for r in printrows:
 alt=r['id']=='trim_tray'
 job='alt-oriented'if alt else 'oriented'
 u=zipfile.ZipFile(io.BytesIO(s.read('studies/s45/print/'+job+'.zip')))
 raw=u.read(r['id']+'.stl')
 assert sha(raw)==r['mesh_sha256']
 p=np.frombuffer(raw,dtype=np.dtype([('n','<3f'),('xyz','<f4',(3,3)),('attrib','<u2')]),offset=84)['xyz'].astype(float)
 area=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
 vol=np.sum(area*p[:,0])/6
 assert len(p)==int(r['triangles'])and abs(vol-float(r['volume_mm3']))<.05
 edges=Counter((tuple(a),tuple(b))for face in p for a,b in zip(face,np.roll(face,-1,axis=0)))
 assert all(x==1 and edges[b,a]==1 for (a,b),x in edges.items())
 x,y,X,Y=map(float,r['xy_minmax_mm'].split())
 edge=min(x,y,256-X,256-Y)-.5
 assert abs(edge-float(r['edge_after_half_mm']))<.002
 seam.append([r['id'],r['rotation'],len(p),round(vol,3),edge,r['total_g'],r['seconds']])
save('print.csv','part rotation facets mm3 reserve_mm g sec',seam)
print('Nine S45 jobs',sum(float(r[-2])for r in seam),'g',sum(int(r[-1])for r in seam),'s, min edge reserve',min(r[4]for r in seam))
print('Distinct from four L23 jobs',not ({r['mesh_sha256']for r in table('plates.csv')} & {r['mesh_sha256']for r in printrows}))

