# SPDX-License-Identifier: MIT
"""Split pod supplement. Dimensional connector corridor only, excluded from dressed assembly."""
import views as v
from views import A,T,I,N,K,G,draw
from PIL import Image,ImageDraw,ImageFont
from assembly import load,Path
import csv,pickle,numpy as np
p=v.p
v.content=[]
with open(p/'alt.bin','rb')as f:
 while True:
  try:k,g,h,s,pts,idx=pickle.load(f)
  except EOFError:break
  v.content.append((k,pts,idx))
for k,q in load(Path('split/lead-reserves.zip').read_bytes()).items():
 pts,idx=q.tessellate(.04,.12)
 v.content.append(('gauge_'+k,np.array([t.toTuple()for t in pts],dtype='f'),np.array(idx,dtype='i')))
def section(k,open_):
 if k.startswith('gauge_R'):return A if open_ else None
 if k.startswith(('Rwall','Rbackup','Rtie','R_rail','transverse_')):return G
 if k.startswith(('Raft','Rfore')):return K if 'tread'in k else N
 if k in ('Rf_1290','Ra_1290'):return T
 if k=='R_tray':return N
 if k.startswith('R_post'):return A
 if k.startswith('P9_R_') and '1_'not in k:return G
 if k.startswith('W9_R_')and k.endswith(('crown','sweep','flash'))and 'nose_flash'not in k and not open_:
  return (A if 'flash'in k else I if 'crown'in k else N,(0,-148,0))
draw('saddle',lambda k:section(k,1),(-1,-2,.9))
draw('opened',lambda k:section(k,0),(.61,-1,1.16))
a=Image.new('RGB',(2280,1360),'white')
d=ImageDraw.Draw(a);ink='#112940';m='#106868'
def label(x,y,s,z=31,c=ink,b=False,w=1040):
 f=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',z)
 assert d.textlength(s,font=f)<w,s
 d.text((x,y),s,fill=c,font=f)
d.rectangle((0,0,2280,168),fill=ink)
label(48,22,'SPARK-1    /    S46    +    G46       •       ALTERNATIVE LAYOUT',30,'#FFA35B',True,2140)
label(46,71,'A separate power bay above each wheel pair',60,'white',True,2140)
for i,(f,t,lines) in enumerate([('saddle','01     Metal support and cable study',[
 'Two module gauges sit in a metal tray. The orange',
 'members connect the tray to the rail. The two curved',
 'guides reserve lead space behind the shelf. Connector',
 'location, retention and the electrical path remain open.']),
 ('opened','02     Removable sculpted panels',[
 'The crowns sit 4.2 mm higher. The sweep and orange',
 'trim travel with each panel. Leaving the central orange',
 'strip behind obstructs lateral access. Remove the three',
 'panels in the model before checking the tray corridor.'])]):
 x=1140*i
 b=Image.open(p/(f+'.png'));b.thumbnail((1110,734));a.paste(b,(x+15,171))
 label(x+46,916,t,38,m,True)
 for j,s in enumerate(lines):label(x+47,994+47*j,s,34)
d.rectangle((45,1228,2235,1233),fill='#C85720')
label(45,1265,'HOLD     Drive current, stopping, wire protection and independent support remain unqualified.',35,ink,True,2180)
a.save('illustration/S46-bay.png')
a.thumbnail((858,560));a.save(p/'mini-bay.png')

