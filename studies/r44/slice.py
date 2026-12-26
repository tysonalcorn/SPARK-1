"""Offline CLI study only. Supply verified local CLI and preset inputs. No printer I/O."""
from packet import *
import json,os,sys,subprocess,concurrent.futures
base=Path('slicer-local').resolve()
presets=[json.loads((base/f'profile-{i}.json').read_bytes())for i in range(17)]
for i,item in enumerate(tab('presets')):
 assert digest((base/f'profile-{i}.json').read_bytes())==item['sha256']
assert digest((base/'orca.appimage').read_bytes())=='aea86c5739040cec064a9e39b60ed3ac2eaa9e8955d2f5a72a2dc021cb91f594'
def resolve(i,lib):
 seq=presets[:15] if not lib else presets[:2]+presets[4:]
 lookup={p['name']:p for p in seq}
 def inherit(obj):
  d=inherit(lookup[obj['inherits']])if 'inherits'in obj else {}
  return d|{k:v for k,v in obj.items() if k!='inherits'}
 return inherit(presets[i])
def job(i,variant):
 r=tab('plates')[i]
 d=base/variant/('%02d'%i)
 d.mkdir(exist_ok=True,parents=True)
 f=d/(r['id']+'.stl');f.write_bytes(mesh(r))
 machine,recipe,material=[resolve(n,variant=='library')for n in [5,10,0]]
 assert all(machine['name']in v['compatible_printers']for v in [recipe,material])
 recipe.update(curr_bed_type='Textured PEI Plate',brim_width='8',brim_type='outer_only',skirt_loops='0',enable_prime_tower='0',enable_arc_fitting='0',support_type='normal(auto)',support_on_build_plate_only='0',enable_support=str(int(r['support']!='off')))
 for name,obj in zip(['machine','recipe','filament'],[machine,recipe,material]):
  (d/(name+'.json')).write_text(json.dumps(obj))
 for k in ['out','data','home']:(d/k).mkdir(exist_ok=True)
 env={'HOME':str(d/'home'),'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8'}
 with (d/'trace.log').open('wb')as stream:
  cp=subprocess.run([str(base/'squashfs-root/AppRun'),'--datadir',str(d/'data'),'--outputdir',str(d/'out'),'--load-settings',str(d/'machine.json')+';'+str(d/'recipe.json'),'--load-filaments',str(d/'filament.json'),'--slice','0','--orient','0','--arrange','0',str(f)],cwd=d,stdout=stream,stderr=subprocess.STDOUT,env=env,timeout=280)
 out=d/'out/plate_1.gcode'
 assert cp.returncode==0 and out.is_file(),(d,cp.returncode)
 print(variant,i,f.name,out.stat().st_size,flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  list(pool.map(lambda i:job(i,sys.argv[1]),[int(x) for x in sys.argv[2:]]))
