# SPDX-License-Identifier: MIT
"""Split pod supplement. EE47-D overlay, separate from the parked reference."""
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
import cadquery as cq
for line,q in zip(csv.DictReader(open('results/electrical-map.csv')),cq.importers.importStep('split/electrical.step').val().Solids(),strict=True):
 k=line['id']
 pts,idx=q.tessellate(.04,.12)
 v.content.append(('gauge_'+k,np.array([t.toTuple()for t in pts],dtype='f'),np.array(idx,dtype='i')))
def section(k,open_):
 if k.startswith('gauge_R'):
  if k.endswith('guard'):return (G,(0,0,30))if open_ else G
  return K if 'mates' in k or 'gland'in k else A
 if k.startswith(('Rwall','Rbackup','Rtie','R_rail','transverse_')):return G
 if k.startswith(('Raft','Rfore')):return K if 'tread'in k else N
 if k in ('Rf_1290','Ra_1290'):return T
 if k=='R_tray':return N
 if k.startswith('R_post'):return A
 if k.startswith('P9_R_') and '1_'not in k:return G
 if k.startswith('W9_R_')and k.endswith(('crown','sweep','flash'))and 'nose_flash'not in k and not open_:
  return (A if 'flash'in k else I if 'crown'in k else N,(0,-148,0))
draw('fullwire',lambda k:section(k,1),(-1.1,-.8,.63))
draw('fullguard',lambda k:section(k,0),(-1.02,-1,1.12))
a=Image.new('RGB',(2280,1360),'white')
d=ImageDraw.Draw(a);ink='#112940';m='#106868'
def label(x,y,s,z=31,c=ink,b=False,w=1040):
 f=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',z)
 assert d.textlength(s,font=f)<w,s
 d.text((x,y),s,fill=c,font=f)
d.rectangle((0,0,2280,168),fill=ink)
label(48,22,'SPARK-1    /    S46    +    G46    +    EE47 D       •       ALTERNATIVE LAYOUT',30,'#FFA35B',True,2140)
label(46,71,'Cable protection under the raised crown',60,'white',True,2140)
for i,(f,t,lines) in enumerate([('fullwire','01     Terminal shield lifted for clarity',[
 'Orange shows the 14 mm loom and terminal gauges.',
 'The gland has only 1 mm radial clearance. A 2 mm',
 'vertical offset fouls the gland on both sides. Actual',
 'F2 locations and mechanical anchors remain open.']),
 ('fullguard','02     Side panels offset for review',[
 'All 160 sampled cover positions clear the electrical',
 'gauges. The rear and axial connector paths clear at',
 'nominal alignment. A real harness needs isolation,',
 'strain relief and capture before any service test.'])]):
 x=1140*i
 b=Image.open(p/(f+'.png'));b.thumbnail((1110,734));a.paste(b,(x+15,171))
 label(x+46,916,t,38,m,True)
 for j,s in enumerate(lines):label(x+47,994+47*j,s,34)
d.rectangle((45,1228,2235,1233),fill='#C85720')
label(45,1265,'HOLD     Drive current, stopping, wire protection and independent support remain unqualified.',35,ink,True,2180)
a.save('illustration/S46-wiring.png')
a.thumbnail((858,560));a.save(p/'mini-wiring.png')


