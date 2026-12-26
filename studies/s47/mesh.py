# SPDX-License-Identifier: MIT
from base47 import *
import numpy as np,pickle,re
D=load((out/'S47.zip').read_bytes())
F=get('finish')
style={}
for r in read(Path('parts/prior.csv').read_bytes()):
 style.setdefault(r['id'],[]).append((r['region'],int(r['removable']),r['shader']))
def swatch(k):
 if k.endswith('_panel')and re.match('L[0-3]_',k):return 1,'+neck46'
 if re.match('L[0-3]_',k):return 1,'+384963'
 if k in ['Daft_cover','Dfore_cover','Ufore_cover','Uaft_cover']:return 1,'+drive47'
 if k.endswith('_cowl'):return 1,'+top47'
 if k=='shield':return 1,'+nose47'
 if k.startswith(('front-','front8','Dlid_M4','Ulid_M4'))or '_M4_'in k and k.startswith('AM'):return 1,'+254063'
 if k.endswith('0pack'):return 0,'+087E7A'
 if k.endswith(('SB50','XT60','0tail','ends')):return 0,'+EF7522'
 if k in ['AM','DC24']or k.startswith(('cold','J0','J1','J2','J3')):return 0,'+193D57'
 if k.startswith(('iGVD','protected')):return 0,'+2D676E'
 if k.endswith(('_dog','0lock0','0lock1')):return 0,'+F18726'
 if k.startswith(('Dwing','Uwing')):return 0,'+435F77'
 if 'beam' in k or 'face_bar'in k or k.startswith('mast'):return 0,'+718899'
 if k.startswith('Q') and k.endswith('_shell'):return 1,'+neck46'
 if re.match('Q[0-3]_',k):return 1,'+374860'
 if k.startswith('J24_plinth'):return 1,'+20355A'
 if re.match('J24_M4_[0-3]_',k):return 1,'+34465C'
 if k.startswith('J24_boss'):return 0,'+5B7185'
 if k in ['S46_return','S46_apron','S46_rear']:
  return 1,'+'+dict(S46_return='loop46',S46_apron='tray',S46_rear='keel')[k]
 if k.startswith('W9_') and k.endswith(('nose_door','tail_door')):return 1,'+shroud46'
 if k.endswith(('backup_HTH','_tread')):return 0,'+232937'
 if k.startswith('G46_'):return 0,'+182E48'
 if k=='H20':return 0,'+0D807C'
 if k in ['AM','B5','HC']:return 0,'+133759'
 if k.startswith('PP'):return 0,'+D86821'
 if k.startswith('lead'):return 0,'+AD4921'
 if k.startswith('K24_SL09'):return 0,'+5B8792'
 if k.endswith(('wall','_rail')) or k.startswith('transverse_'):return 0,'+566F84'
 if k.endswith(('aft_body','fore_body','aft_head','fore_head')):return 0,'+31435B'
 if k in ['heel_rest','nose_rest','base','rear','nose','stop','tow']:return 0,'+DA7828'
 return 0,'+99A8B2'
def subset(k,h,b):
 if h:
  if k.startswith(('W9_','P9_')):return 'pod'
  if k.startswith('S46_'):return 'return'
  if b[2]>915:return 'topskin'
  return 'shell'
 if (b[2]>880 or k.startswith('J24_boss')) and b[1]>-186:return 'neck'
 if k.startswith(('G28_','G44_','G46_','G23_','V25_','R9_','H27_','bezel_arm')):return 'arm'
 if k in ['H20','base','nose','nose_rest','rear','heel_rest','tow','stop','rear_shim']or k.startswith(('lead','liner','sidepad','guard','cap-','PP')):return 'energy'
 if b[5]<=224:return 'running'
 return 'structure'
special=[]
omit={'D24_exclusion','S25_dummy'}
assert omit.issubset(D)
rows=[];ids=[]
with open('../../work/frames/scene.bin','wb')as f:
 for n,(k,q)in enumerate(D.items()):
  if k in omit:continue
  seq=style.get(k,[(k,*swatch(k))])
  if k in special:seq=[(k,*swatch(k))]
  assert len(set(i[1]for i in seq))==1
  b=bbox(q);g=subset(k,seq[0][1],b)
  ids.append([k,g,seq[0][1],*[round(t,5)for t in b]])
  for name,h,s in seq:
   v=F[name] if name in F and norm(name)!=k else q
   nodes,tris=v.tessellate(.06,.105)
   assert len(tris)>0
   p=np.array([x.toTuple()for x in nodes],dtype='f')
   idx=np.array(tris,dtype='i')
   rows.append([k,name,g,h,s,len(tris)])
   pickle.dump((k,g,h,s,p,idx),f,protocol=4)
  if n%300==0:print(n,k,flush=True)
assert len(ids)==2160
wr('surfaces','id region stage removable shader triangles',rows)
wr('index','id stage removable x0 y0 z0 x1 y1 z1',ids)
print(len(ids),len(rows),sum(i[2]for i in ids))

