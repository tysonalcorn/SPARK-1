"""SPARK-1 R52. S47 STL file reconciliation, optional offline profile replay on the heaviest alternate print. No printer control."""
from pathlib import Path
import sys,csv,zipfile,hashlib,json,numpy as np,subprocess,tempfile,os,re
from collections import Counter
where=Path('../S47/studies/s47/print')
rows=lambda n:list(csv.DictReader((where/(n+'.csv')).open()))
sha=lambda x:hashlib.sha256(x).hexdigest()
fmt=np.dtype([('n','<f4',3),('t','<f4',(3,3)),('a','<u2')])
idx=rows('index')
used={}
for r in idx:
 assert int(r['release'])==0
 f=r['stl_archive']
 with zipfile.ZipFile(where/f)as z:b=z.read(r['part']+'.stl')
 assert sha(b)==r['sha256']
 m=next(x for x in rows('plates' if f=='oriented.zip' else f[:-4]) if x['id']==r['part'])
 assert (m['mesh_sha256'],m['total_g'],m['seconds'])==(r['sha256'],r['mass_g'],r['time_s'])
 t=np.frombuffer(b[84:],fmt)['t'].astype(float)
 a,v,c=t.transpose((1,0,2));vol=(np.cross(a,v)*c).sum()/6
 p=t.reshape((-1,3));size=np.ptp(p,axis=0)
 assert np.allclose(size,list(map(float,m['mm_xyz'].split())),atol=.002)
 assert abs(vol-float(m['volume_mm3']))<.15,(r['part'],vol,m['volume_mm3'])
 assert len(t)==int(m['triangles'])==int.from_bytes(b[80:84],'little')
 margin=min(p[:,:2].min(),256-p[:,:2].max())
 assert margin>8 and p[:,2].max()<256 and p[:,2].min()>=-1e-3
 used[sha(b)]=margin
 if r['part']=='shield':shield=b
print('Rows / unique indexed STLs / min bare XY edge',len(idx),len(used),min(used.values()))
for s in sorted({r['scope']for r in idx}):
 seq=[r for r in idx if r['scope']==s for _ in range(int(r['count']))]
 print('Changed job only, scope / pieces / total g / support XY g / s / min edge',s,len(seq),*[round(sum(float(r[k])for r in seq),3)for k in ['mass_g','supportXY_g','time_s']],min(float(r['min_edge_mm'])for r in seq))
if len(sys.argv)<2:sys.exit()
q=Path(sys.argv[1]).resolve()
app=q/'squashfs-root/AppRun'
assert sha(app.read_bytes())=='3671759b66f3176d099b0a144eb3b048c752c975446b3c8ab11c5aee0ae49ad5'
assert sha((app.parent/'bin/orca-slicer').read_bytes())=='226b81cbdab75a57b81fc91fb93bb9a00c54c1d772aea28a9dc15c5b92f05960'
cfg=[]
for r in rows('profiles'):
 b=(q/('profile-'+r['index']+'.json')).read_bytes()
 assert sha(b)==r['sha256']
 cfg.append(json.loads(b))
def flat(d):
 return (flat(next(x for x in cfg if x['name']==d['inherits'])) if 'inherits' in d else {})|{k:v for k,v in d.items() if k!='inherits'}
m,s,f=[flat(cfg[i]) for i in [5,10,0]]
s.update(curr_bed_type='Textured PEI Plate',brim_width='8',brim_type='outer_only',skirt_loops='0',enable_prime_tower='0',enable_arc_fitting='0',support_type='normal(auto)',support_on_build_plate_only='0',enable_support='1')
def replay(angle,axis='x'):
 b=bytearray(shield);r=np.frombuffer(b,fmt,offset=84)
 if angle:
  a=angle*np.pi/180;u,v=round(np.cos(a)),round(np.sin(a))
  mat=np.array([[1,0,0],[0,u,-v],[0,v,u]]) if axis=='x' else np.array([[u,0,v],[0,1,0],[-v,0,u]])
  r['n']=r['n']@mat.T
  p=r['t']@mat.T
  lo=p.min((0,1));hi=p.max((0,1))
  r['t']=p+[128-(lo[0]+hi[0])/2,128-(lo[1]+hi[1])/2,-lo[2]]
 with tempfile.TemporaryDirectory() as folder:
  d=Path(folder)
  for n,o in zip('msf',[m,s,f]):(d/n).with_suffix('.json').write_text(json.dumps(o))
  for x in ['conf','home','out']:(d/x).mkdir()
  (d/'shield.stl').write_bytes(b)
  cp=subprocess.run([str(app),'--datadir',str(d/'conf'),'--outputdir',str(d/'out'),'--load-settings',str(d/'m.json')+';'+str(d/'s.json'),'--load-filaments',str(d/'f.json'),'--slice','0','--orient','0','--arrange','0',str(d/'shield.stl')],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=280,env=dict(HOME=str(d/'home'),TMPDIR=folder,PATH=os.defpath,LANG='C.UTF-8',LC_ALL='C.UTF-8'))
  assert cp.returncode==0,cp.stdout[-500:]
  x=y=z=h=0;edge=999;categories=Counter();cat='';cfgout={}
  for line in (d/'out/plate_1.gcode').open():
   if line.startswith(';TYPE:'):cat=line[6:].strip()
   if line.startswith('; ') and ' = 'in line:
    k,v=line[2:].strip().split(' = ',1) if ' = 'in line[2:].strip() else ('','')
    cfgout[k]=v
   if line.startswith(('G0 ','G1 ')):
    args={w[0]:float(w[1:])for w in line.partition(';')[0].split()[1:]if w[0]in'XYZE'}
    a,b,z=args.get('X',x),args.get('Y',y),args.get('Z',z)
    if cat and cat!='Custom' and (a,b)!=(x,y) and args.get('E',0)>0:
     edge=min(edge,x,y,a,b,256-max(x,y,a,b));h=max(h,z)
     categories[cat]+=args['E']*np.pi*.875**2*.00127
    x,y=a,b
  assert cfgout['printer_settings_id']=='Flashforge Creator 5 Pro 0.4 nozzle' and cfgout['enable_prime_tower']=='0'
  print('Additional rotation, total g, support XY g, time, edge, Zmax, brim g',axis,angle,cfgout['filament used [g]'],round(sum(y for x,y in categories.items() if x.startswith('Support')),2),cfgout['estimated printing time (normal mode)'],round(edge-.5,3),h,round(categories['Brim'],2),flush=True)
for t in [0,180,90,-90]:replay(t)
for t in [90,-90]:replay(t,'y')

