# SPDX-License-Identifier: MIT
"""Original dimensioned CAD views for S47. Read scene.bin only from own mesh.py output."""
import ctypes as ct, numpy as np, pickle, csv, os
from PIL import Image,ImageFilter,ImageDraw
from pathlib import Path
p=Path('../../work/frames')
lib=ct.CDLL(str((p/'depth.so').resolve()))
lib.mesh.restype=None
lib.mesh.argtypes=[ct.c_int]*3+[ct.c_void_p]*5
B={r['id']:np.array([float(r[t])for t in 'x0 y0 z0 x1 y1 z1'.split()])for r in csv.DictReader(open('results/bounds.csv')) if r['width']=='630'}
content=[]
with open(p/'alt.bin','rb')as file:
 while True:
  try:k,g,h,s,v,i=pickle.load(file)
  except EOFError:break
  content.append((k,v,i))
A='EC7A31';T='138888';G='C7D4DD';I='E9E0C7';N='36547A';K='45515D';T2='55B2A5'
def chassis(k):return k.startswith(('Lfore','Rfore','Raft','Laft','Rwall','Lwall','Rtie','Ltie','Lbackup','Rbackup','transverse_','K29_','R_rail','L_rail'))
def base(k):
 if not chassis(k):return
 if k.startswith('transverse') or 'tie_'in k:return A
 if 'backup' in k:return T
 if k.endswith(('body','head','tread','plug')):return
 if '_bolt'in k or '_nut'in k:return K
 return G
def lead(k):
 if k.startswith('S25_line'):return A
 if k.startswith(('S45_','S25_','T26_','H27_','T29_','bezel_M3','G46_hi','G46_lo')):return T if k.startswith(('S25_','S45_'))else G
 if k.startswith('S46_'):return (N if k=='S46_rear'else I if k=='S46_return' else T,(90,0,0)if k.endswith('apron')else (0,-175,0))
 if B[k][0]>180 and B[k][2]>393 and B[k][-1]<461:return G
def draw(tag,style,direction=(1,-1.6,1),extra=[],W=1640,H=1090):
 view=np.array(direction,dtype=float);view/=np.linalg.norm(view)
 U=np.cross([0,0,1],view);U/=np.linalg.norm(U);V=np.cross(U,view);rot=np.stack((U,V,view)).T.astype('f')
 items=[]
 for k,v,i in content+extra:
  st=style(k)
  if st is None:continue
  c,t=(st,(0,0,0))if isinstance(st,str)else st
  items.append((k,(v+np.array(t,dtype='f'))@rot,np.ascontiguousarray(i,dtype=np.int32),np.frombuffer(bytes.fromhex(c),dtype='u1')))
 a=np.min([v.min(0)for k,v,i,c in items],0);b=np.max([v.max(0)for k,v,i,c in items],0)
 factor=min(W/(b[0]-a[0]),H/(b[1]-a[1]))*.938
 z=np.full((H,W),-10000,'f');pix=np.full((H,W,3),255,'u1')
 for k,v,i,c in items:
  pts=np.ascontiguousarray((v-(a+b)/2)*factor+[W/2,H/2,0],dtype='f')
  lib.mesh(W,H,len(i),*(x.ctypes.data for x in (pts,i,c,z,pix)))
 E=(np.abs(z-np.roll(z,1,0))>4)|(np.abs(z-np.roll(z,1,1))>4)
 pix[E]=pix[E]*.42+np.array([10,28,46])*.58
 fig=Image.fromarray(pix)
 fig.save(p/(tag+'.png'))
 print(tag,len(items),flush=True)

def c47(k):
 if k.startswith(('Lf_','La_')):return (T,(0,0,105))
 if k.startswith('L_post'):return K
 if k=='L_tray':return G
 if k.startswith(('Lloom','Lflag','Lmates')):return A
 if k=='Lguard':return (N,(0,0,155))
 if k.startswith('C47_L'):return A if k.endswith(('ferrule',))else K if ('M4'in k or 'insert'in k)else N
def detail(k):
 if k.startswith('C47_L'):
  top=('_cap'in k or 'lid'in k)
  return (A if 'M4'in k or 'ferrule'in k else T if 'insert'in k else N,(0,0,(38 if 'M4'in k else 22)if top else 0))
def station(k):
 if k=='Lwall':return G
 if k.startswith('Lbackup'):return (K if k.endswith('HTH')else T,(0,115 if k.endswith(('HTH','keeper','end'))else -55 if k.endswith('inboard')else 0,0))
 if k.startswith('LC47'):return (A if 'seat' not in k else N,(0,-28 if 'spreader'in k else 46 if 'seat'in k else 18,0))
def bridge(k):
 if k.startswith('transverse'):return K
 if k.startswith('J'):return None
 if k.startswith('cold'):return T
 if k.startswith('iGVD'):return N
 if k.startswith('C47deck'):return (A,(0,0,25))
 if k.startswith('C47lug'):return A
 if k=='service_plinth':return G
def ring(k):
 if k.startswith(('J24_plinth','J24_boss')):return G
 if k[:3]in ['L0_','L1_','L2_','L3_']:
  v= B[k];u=np.array([v[0]+v[3],v[1]+v[4],0])
  if k.endswith('panel'):return (N,u/np.linalg.norm(u)*67)
  if 'M4x16'in k:return (A,u/np.linalg.norm(u)*111)
  return T
def shoulder(k):
 if k.startswith('G46_'):return A if k.endswith('90')else G if 'channel'in k else N
 if k.startswith(('R9_','G28_','V25_')) and B[k][5]>660:return T if k.startswith('R9_')else G
def rail(k):
 if k.startswith('Dwing'):return (A if 'M4'in k or 'dog'in k else N,(0,0,28 if 'dog'in k else -43 if 'M4'in k else 0))
 if k=='D0bed':return G
 if k=='D0tray':return (T,(0,-48,0))
def read_patch(name):
 from common import load
 for k,t in load(Path('results/'+name+'.zip').read_bytes()).items():
  nodes,ids=t.tessellate(.1,.18)
  yield k,np.array([v.toTuple()for v in nodes],dtype='f'),np.array(ids,dtype='i')
if __name__=='__main__':
 draw('structure',base,(1,-1.45,.97));draw('guides',c47,(-.82,1.85,.98));draw('shoe',detail,(1,-1.5,.95));draw('return',lead,(.4,-1,.48));draw('collar',ring,(1,-1.1,.63));draw('joint',shoulder,(1,-1,.48))
 T0=list(read_patch('bridge-test'));keys={k for k,t,u in T0}
 content=[a for a in content if a[0]not in keys]+T0
 draw('capture',station,(1.1,.53,.48));draw('bridge',bridge,(1,-1.75,1))
 content=[]
 for name in ['parts/keys.zip','results/EE48-moved-key.zip']:
  from common import load
  d=load(Path(name).read_bytes())
  if name.startswith('parts'):
   from base47 import loadG
   d['D0tray']=loadG()['D0tray']
  else:d['D0tray']=d.pop('floor')
  content=[]
  for k,t in d.items():
   if not rail(k):continue
   nodes,ids=t.tessellate(.1,.18);content.append((k,np.array([v.toTuple()for v in nodes],dtype='f'),np.array(ids,dtype='i')))
  draw('stop'if name.startswith('parts')else 'reindexed',rail,(.96,1.5,1.02))

