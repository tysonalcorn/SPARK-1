# SPDX-License-Identifier: MIT
"""Original dimensioned CAD views for S46. Read scene.bin only from own mesh.py output."""
import ctypes as ct, numpy as np, pickle, csv, os
from PIL import Image,ImageFilter,ImageDraw
from pathlib import Path
p=Path('../../work/frames')
lib=ct.CDLL(str((p/'depth.so').resolve()))
lib.mesh.restype=None
lib.mesh.argtypes=[ct.c_int]*3+[ct.c_void_p]*5
panels={r['member']:r['group'] for r in csv.DictReader(open('results/pod-groups.csv'))}
cart={r['id']for r in csv.DictReader(open('traction/cart.csv')) if r['group']in ('cart','cap')}
B={r['id']:np.array([float(r[t])for t in 'x0 y0 z0 x1 y1 z1'.split()])for r in csv.DictReader(open('results/index.csv'))}
content=[]
with open(p/'scene.bin','rb')as file:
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
def wheels(k):
 if k.startswith(('Laft','Raft','Lfore','Rfore')):return K if 'tread'in k else A if 'plug'in k else N
 if k in panels:return (A if 'door' in k else N,(0,88 if panels[k][0]=='L' else -88,0))
 return base(k)
def lead(k):
 if k.startswith('S25_line'):return A
 if k.startswith(('S45_','S25_','T26_','H27_','T29_','bezel_M3','G46_hi','G46_lo')):return T if k.startswith(('S25_','S45_'))else G
 if k.startswith('S46_'):return (N if k=='S46_rear'else I if k=='S46_return' else T,(90,0,0)if k.endswith('apron')else (0,-175,0))
 if B[k][0]>180 and B[k][2]>393 and B[k][-1]<461:return G
def collar(k):
 if k.startswith(('J24_M4_','J24_plinth','J24_boss','G28_R_web','Q2_')):return A if 'blank'in k or k in ('J24_M4_2_2','J24_M4_2_3') else N if k.startswith('J24') else T if 'web'in k else I
 if k.startswith(('Q0_','Q1_','Q3_')):return G
def panelsplit(k):
 if k.startswith('Q2'):
  dz=(0,0,0)
  if 'strip'in k:dz=(12,12,36)
  if 'blank' in k:dz=(-21,-21,0)
  return (N if 'shell'in k else A if 'blank'in k else T,dz)
 if k.startswith(('J24_plinth2','J24_boss2','J24_M4_2_')):return (G if 'M4'not in k else A,(-14,-21,0) if k.endswith(('_2','_3')) else (0,0,0))
def bay(k):
 if k in cart:return (T if k=='H20' else A if k.startswith(('lead','PP','cap')) else '6C9EAA',(248,0,0))
 if k in ('HC','B5','AM'):return A
 if k.startswith(('P9','W9','T8','S9')):return
 if B[k][2]>229 and B[k][5]<350:return N
 if k.startswith(('F24','K29','L_rail','R_rail','C30','K30')):return G
 if chassis(k):return G if not 'tread'in k else N
 if k.startswith('T29'):return G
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
if __name__=="__main__":
 draw('ties',base)
 draw('outer',wheels,(.78,-1.2,.95))
 draw('line',lead,(.31,-1,.55))
 draw('ring',collar,(-1,-2,.8))
 draw('strip',panelsplit,(-1.22,-1.6,1))
 draw('bay',bay,(.67,-1,.39))
if __name__=='__main__':
 from assembly import load
 for alt in ('aft','flat','edge'):
  V=load(Path('traction/'+alt+'.zip').read_bytes());extra=[]
  for k,sh in V.items():
   tr,idx=sh.tessellate(.2,.25);extra.append(('X_'+k,np.array([v.toTuple() for v in tr],dtype='f'),np.array(idx,dtype='i')))
  def altstyle(k):
   if k.startswith('X_cart_'):return A
   if k.startswith('X_'):return None if 'window'in k or 'roof'in k else T
   if chassis(k):return N if 'tread'in k else G
   if k in cart:return I
   if k.startswith('W9_'):return G
   if k in ('HC','B5','AM'):return K
  draw(alt,altstyle,(-1,1.55,.85),extra)

