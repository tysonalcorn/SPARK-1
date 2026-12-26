# SPDX-License-Identifier: MIT
"""Render the exact S44/L22 merge. Blender 4.3.2 with freshly rebuilt local caches only."""
from pathlib import Path
from mathutils import Vector
import csv,sys,pickle,math,numpy as np,bpy,bmesh,hashlib,zipfile,io
from functools import lru_cache
p,q,samples,height,mode=sys.argv[sys.argv.index('--')+1:]
p=Path(p);q=Path(q)
here=Path(__file__).resolve().parent
mapping={r['id']:r for r in csv.DictReader((here/'results/finish.csv').open())}
for file,sha in [('studio.py','30d2748a133ca7b83ce94170caba5973af0b200c822089d7fca89d39e55dd751'),('joint.zip','51586dd4a6c9ff4ef7bf4905e25c723570558620aad062d41e1372ea74f0b2b0')]:
    assert hashlib.sha256((q/file).read_bytes()).hexdigest()==sha
cad=set(zipfile.ZipFile(q/'joint.zip').read('order.txt').decode().splitlines())
assert len(cad)==1964 and (q/'s44-final.csv').read_bytes()==(here/'results/added.csv').read_bytes()
orig=(q/'studio.py').read_text()
body=(here/'studio.py').read_text()
exec(orig[orig.index('bpy.ops.wm'):orig.index('objs=[]')])
nav='152D50';orange='FA6919';iv='F4E9D6';dark='101929'
exec(body[body.index('@lru_cache'):body.index('data={}')])
S.cycles.samples=int(samples)
S.cycles.adaptive_threshold=.062
S.cycles.adaptive_min_samples=5
S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2
S.view_settings.exposure=.16
S.cycles.sample_clamp_indirect=3
objs=[];groups={};masks=[]
def shade(s):return make(s[1:]) if s.startswith('+')else material(s)
exec(orig[orig.index('def create('):orig.index('groups=defaultdict')].replace('append(material(s))','append(shade(s))'))
wanted={k for k in cad if k not in mapping or mapping[k]['group']=='neck'}
print('L22 scope',len(wanted),flush=True)
for src,head in [(q/'studio.dat',True),(p/'body.pkl',False),(p/'cover.pkl',False)]:
    with src.open('rb') as f:
        while True:
            try:r=pickle.load(f)
            except EOFError:break
            if head:
                k,g,h,s,v,i=r;root=k.split('__')[0]
                if g.startswith('bench') or (root not in wanted and g!='vehicle_lead'):continue
                if k=='H9_opticV_482_LED':s='207552'
                if k.startswith('N9_')and s=='20355A':s='162941'
            else:
                k,g,v,i=r;root=k
                if k not in cad or k in wanted:continue
                a=mapping[k]
                if a['visibility']=='analysis':continue
                h=a['visibility']=='skin';s='+'+a['finish']
                if '-S25_' in k and s in ('+96A6B0','+BAC6CC','+9DAEB7'):s='+253752'
                if '-G23_tie' in k:s='+20355A'
                if '-T29_' in k:s='+152D50'
            masks.append([root,k,int(h),s])
            if len(i):groups.setdefault((h,s),[]).append((v,i))
seen={r[0] for r in masks}
missing=sorted(cad-seen);print('analysis',missing,'leads',len(seen-cad),flush=True)
assert len(missing)==9 and all(mapping[k]['visibility']=='analysis'for k in missing)
with (p/'final-visibility.csv').open('w')as f:
    w=csv.writer(f);w.writerow(['root','finish_region','removable','shader']);w.writerows(masks)
for (h,s),vv in groups.items():
    offset=0;faces=[]
    for v,idx in vv:faces.append(idx+offset);offset+=len(v)
    create('vehicle',h,s,np.concatenate([v for v,i in vv]),np.concatenate(faces))
exec(orig[orig.index('bpy.ops.mesh.primitive_plane_add'):orig.index('for part in sys.argv')].replace('B8A99C','D5C8BD'))
for part in (['skin','frame']if mode=='both'else [mode]):
    center,axis=((.038,0,.592),(0,-1,0)) if part=='side'else ((.022,-.018,.591),(1,-.78,.245))
    out(str(p/('final-'+part)),False,part=='frame',round(.78*int(height)),int(height),1.45,center,axis)

