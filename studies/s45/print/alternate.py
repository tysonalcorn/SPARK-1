# SPDX-License-Identifier: MIT
"""S45 offline deposition study, adapted from SPARK-1 R44. No device I/O."""
import sys,hashlib,os,csv,tempfile,zipfile,json,subprocess,concurrent.futures,re,math
from pathlib import Path
from collections import Counter
import numpy as np
here=Path(__file__).resolve().parent
base=Path(sys.argv[2]).resolve()
sys.path.insert(0,str(Path.cwd()))
from common import load
N=load(Path('results/panel.zip').read_bytes())
import cadquery as cq,io
N['S45_keel']=dict(zip(Path('loop/result/order.txt').read_text().splitlines(),cq.Shape.importBrep('loop/result/assembly.brep').Solids()))['S45_keel']
N['G44_cheek']=load(Path('results/joint.zip').read_bytes())['G44_cheek']
def digest(data):return hashlib.sha256(data).hexdigest()
presets=[]
for row in csv.DictReader((here/'profiles.csv').open()):
 raw=(base/('profile-'+row['index']+'.json')).read_bytes()
 assert digest(raw)==row['sha256']
 presets.append(json.loads(raw))
assert digest((base/'squashfs-root/AppRun').read_bytes())=='3671759b66f3176d099b0a144eb3b048c752c975446b3c8ab11c5aee0ae49ad5'
assert digest((base/'squashfs-root/bin/orca-slicer').read_bytes())=='226b81cbdab75a57b81fc91fb93bb9a00c54c1d772aea28a9dc15c5b92f05960'
def orientations(k,v):
 # Planar supports and projected center of homogeneous solid. No brim or support credit.
 s=int(k.split('_')[-1])
 for case,j,sign in [('outer return',1,-s),('front relief',0,-1),('split edge',1,s),('upright',2,1)]:
  faces=[q for q in v.Faces() if q.geomType()=='PLANE']
  level=min(sign*tuple(t.Center())[j] for t in faces)
  lands=[t for t in faces if abs(sign*tuple(t.Center())[j]-level)<.00001 and sign*tuple(t.normalAt())[j]<-.99999]
  axes=[a for a in range(3) if a!=j]
  ranges=[(min(tuple(z.Center())[a] for t in lands for z in t.Vertices()),max(tuple(z.Center())[a] for t in lands for z in t.Vertices()))for a in axes]
  center=[tuple(v.Center())[a]for a in axes]
  def fmt(x):return ' '.join(str(round(t,3))for t in x)
  yield dict(part=k,bed=case,face_count=len(lands),area_mm2=round(sum(t.Area()for t in lands),2),projection_axes=''.join('XYZ'[a]for a in axes),tangent_vertex_box=fmt([x for ab in ranges for x in ab]),center_mm=fmt(center),projected_center_in_box=int(all(a<=x<=b for (a,b),x in zip(ranges,center))),chosen=int(case=='outer return'),release=0)
def mesh(k,v,axis=(0,1,0),deg=90):
 if k.startswith('cowl_'):
  axis=(1,0,0)
  deg=-90*int(k.split('_')[-1])
 if k=='trim_forearm':
  v=v.rotate((0,0,0),(0,1,0),10)
  axis=(1,0,0)
 if '_U2_' in k:
  axis=(1,0,0)
  deg=0
 if k=='S45_keel':axis=(1,0,0)
 if k=='G44_cheek':
  v=v.translate((-154.6416122,0,-697.4757413)).rotate((0,0,0),(0,-1,0),76)
  axis=(1,0,0)
 if k=='trim_tray':
  axis=(1,0,0);deg=180
 v=v.rotate((0,0,0),axis,deg)
 verts,faces=v.tessellate(.025,.08)
 pts=np.array([tuple(x) for x in verts])
 lo,hi=pts.min(0),pts.max(0)
 pts+=np.array([128,128,0])-np.array([*(.5*(hi+lo))[:2],lo[2]])
 t=pts.astype('f4')[faces].astype(float)
 cr=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 area=np.linalg.norm(cr,axis=1)
 ok=area>1e-9
 t=t[ok]
 vol=np.linalg.det(t).sum()/6
 assert vol>0 and abs(vol/v.Volume()-1)<.002,(k,vol,v.Volume())
 edges=Counter((tuple(a),tuple(b))for tri in t for a,b in zip(tri,tri[[1,2,0]]))
 assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()),k
 records=np.zeros(len(t),dtype=[('n','<3f4'),('t','<9f4'),('a','<u2')])
 records['n']=cr[ok]/area[ok,None]
 records['t']=t.reshape(-1,9)
 data=bytes(80)+len(t).to_bytes(4,'little')+records.tobytes()
 dims=' '.join(f'{x:.3f}' for x in hi-lo)
 print(k,dims,len(t),flush=True)
 return dict(id=k,qty=1,rotation=('Wrist local basis then ' if k=='G44_cheek' else '(0, 1, 0) 10 then ' if k=='trim_forearm' else '')+str(axis)+' '+str(deg),mm_xyz=dims,triangles=len(t),volume_mm3=round(vol,4),mesh_sha256=digest(data),support='auto'),data
def resolve(i):
 seq=presets
 lookup={p['name']:p for p in seq}
 def inherit(obj):
  d=inherit(lookup[obj['inherits']])if 'inherits'in obj else {}
  return d|{k:v for k,v in obj.items() if k!='inherits'}
 return inherit(presets[i])
def audit(file):
 raw=file.read_bytes()
 a=raw.decode().splitlines()
 settings={l.partition(' = ')[0][2:]:l.partition(' = ')[2] for l in a if l.startswith('; ') and ' = ' in l}
 assert settings['printer_settings_id']=='Flashforge Creator 5 Pro 0.4 nozzle' and settings['curr_bed_type']=='Textured PEI Plate' and settings['printable_area']=='0x0,256x0,256x256,0x256'
 assert (settings['printable_height'],settings['brim_width'],settings['brim_type'],settings['enable_prime_tower'])==('256','8','outer_only','0')
 assert settings['filament_settings_id']=='"Flashforge PETG Pro @FF C5P"' and settings['print_settings_id']=='0.20mm Standard @FF C5'
 assert 'M83' in a and 'M82' not in a and 'G90'in a and {l.split()[0]for l in a if re.match('^T[0-9]',l)}=={'T0'}
 assert 'G1 X256 Y0 Z0.2 F6000' in a and 'M140 S85'in a
 sec=sum(int(n)*{'d':86400,'h':3600,'m':60,'s':1}[k]for n,k in re.findall(r'(\d+)([dhms])',settings['estimated printing time (normal mode)']))
 ex=Counter()
 box=[999,999,-1,-1]
 x=y=z=h=layers=w=0
 tag='Custom'
 for l in a:
  if l.startswith(';TYPE:'):tag=l[6:]
  elif l.startswith(';WIDTH:'):w=max(w,float(l[7:]))
  elif l.startswith(';LAYER_CHANGE'):layers+=1
  elif l.startswith(('G2 ','G3 ','G91','G92')):assert not layers or tag=='Custom'
  elif l.startswith(('G0 ','G1 ')):
   d={s[0]:float(s[1:])for s in l.split(';',1)[0].split()[1:] if s[0] in 'XYZE'}
   nx,ny,z=d.get('X',x),d.get('Y',y),d.get('Z',z)
   if tag!='Custom' and layers and d.get('E',0)>0 and (x!=nx or y!=ny):
    ex[tag]+=d['E']
    box=[min(box[0],nx,x),min(box[1],ny,y),max(box[2],nx,x),max(box[3],ny,y)]
    h=max(h,z)
   x,y=nx,ny
 g=math.pi*.875**2*1.27/1000
 return dict(layers=layers,seconds=sec,total_g=float(settings['filament used [g]']),support_xy_g=round((ex['Support']+ex['Support interface'])*g,2),brim_xy_g=round(ex['Brim']*g,2),xy_minmax_mm=' '.join(map(str,box)),edge_after_half_mm=round(min(*box[:2],256-max(box[2:]))-.5,3),max_deposited_z=h,largest_width_tag=round(w,5),tool='T0',support='auto' if int(settings['enable_support'])else 'off',prime_tower='off'),[settings[k] for k in ['nozzle_temperature_initial_layer','nozzle_temperature','nozzle_temperature_range_high','first_layer_bed_temperature']]
def job(pair):
 r,data=pair
 with tempfile.TemporaryDirectory(dir=here) as work:
  return temporary(r,data,Path(work))
def temporary(r,data,d):
 f=d/(r['id']+'.stl');f.write_bytes(data)
 machine,recipe,material=[resolve(n)for n in [5,10,0]]
 assert all(machine['name']in v['compatible_printers']for v in [recipe,material])
 recipe.update(curr_bed_type='Textured PEI Plate',brim_width='8',brim_type='outer_only',skirt_loops='0',enable_prime_tower='0',enable_arc_fitting='0',support_type='normal(auto)',support_on_build_plate_only='0',enable_support=str(int(r['support']!='off')))
 for name,obj in zip(['machine','recipe','filament'],[machine,recipe,material]):
  (d/(name+'.json')).write_text(json.dumps(obj))
 for k in ['out','data','home']:(d/k).mkdir(exist_ok=True)
 env={'TMPDIR':str(d),'HOME':str(d/'home'),'PATH':os.defpath,'LANG':'C.UTF-8','LC_ALL':'C.UTF-8'}
 with (d/'trace.log').open('wb')as stream:
  cp=subprocess.run([str(base/'squashfs-root/AppRun'),'--datadir',str(d/'data'),'--outputdir',str(d/'out'),'--load-settings',str(d/'machine.json')+';'+str(d/'recipe.json'),'--load-filaments',str(d/'filament.json'),'--slice','0','--orient','0','--arrange','0',str(f)],cwd=d,stdout=stream,stderr=subprocess.STDOUT,env=env,timeout=280)
 out=d/'out/plate_1.gcode'
 assert cp.returncode==0 and out.is_file(),(d,cp.returncode)
 q,temp=audit(out)
 assert q['largest_width_tag']<=1.0 and q['brim_xy_g']>0 and q['edge_after_half_mm']>0 and q['max_deposited_z']<256
 q.update(zip(('first_C','run_C','high_C','bed_C'),temp))
 print(r['id'],q,flush=True)
 return r|q|dict(release=0)
cmp=[r for k in ('cowl_-1','cowl_1')for r in orientations(k,N[k])]
with (here/'alt-orientation.csv').open('w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(cmp[0]),lineterminator='\n');w.writeheader();w.writerows(cmp)
jobs=[mesh(k,v) for k,v in N.items() if k=='trim_tray']
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 rows=list(pool.map(job,jobs))
with (here/'alt-plate.csv').open('w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
with zipfile.ZipFile(here/'alt-oriented.zip','w') as z:
 for info,data in jobs:z.writestr(zipfile.ZipInfo(info['id']+'.stl'),data,compress_type=zipfile.ZIP_DEFLATED)