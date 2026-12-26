"""Read-only digital job audit. No machine files are distributed."""
from packet import *
import numpy as np,re,urllib.parse,json
p=Path('slicer-local')
sources=[]
for i,n in enumerate(Path('profile-paths.txt').read_text().splitlines()):
 h=digest((p/f'profile-{i}.json').read_bytes())
 u='https://raw.githubusercontent.com/OrcaSlicer/OrcaSlicer/v2.5.4/'+urllib.parse.quote(n)
 if i<15:
  r=tab('presets')[i]
  assert r['sha256']==h
  stat='pinned' if urllib.parse.unquote(u)==urllib.parse.unquote(r['source']) else 'corrected URL'
 else:stat='library variant'
 sources.append([i,u,h,stat])
Path('profile-sources.csv').write_bytes(csvbytes([['index','upstream','sha256','status']]+sources))
print(Counter(x[-1] for x in sources))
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
out=[]
for i,r in enumerate(tab('plates')):
 b=mesh(r)
 t=np.frombuffer(b,offset=84,dtype='3f4,(3,3)f4,u2')['f1'].astype(float)
 v=np.linalg.det(t).sum()/6
 assert v>0
 for k in ['recorded','library']:
  f=p/k/f'{i:02}'/'out'/'plate_1.gcode'
  if k=='library'and not f.exists():continue
  q,temps=audit(f)
  diff=[a for a,x in q.items() if (r[a]!=str(x) if type(x)==str else abs(float(r[a])-x)>.000001)]
  if diff: print(i,k,[(a,r[a],q[a])for a in diff])
  out.append([i,k,r['id'],r['up'],r['mesh_sha256'],round(v,2),*q.values(),*temps,' '.join(diff),0])
Path('slice-audit.csv').write_bytes(csvbytes([['index','variant','id','up','mesh_sha256','stl_mm3',*q.keys(),'first_C','run_C','high_C','bed_C','mismatches','release']]+out))
print('temperatures',Counter((r[1],*r[-6:-2])for r in out))
assert len(out)==25
for selection in [range(2,10),range(10,18),[0,1,*range(10,21)]]:
 x=[r for r in out if r[0]in selection and r[1]=='recorded']
 print(len(x),[round(sum(y[j] for y in x),3)for j in [7,8,9,10]],min(y[12]for y in x),max(y[13]for y in x))
