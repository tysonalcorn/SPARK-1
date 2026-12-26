# SPDX-License-Identifier: MIT
"""Separate supplemental illustration. Identical projection for both views."""
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
p=Path('../../work/frames')
w,h=1008,1260
a=Image.new('RGB',(w*2,h+350),'#F9F8F3')
d=ImageDraw.Draw(a);ink='#112940';blue='#345268';white='#FBFAF5'
def text(x,y,txt,z,c=ink,bold=False):
 f=ImageFont.truetype('DejaVuSans'+('-Bold'if bold else '')+'.ttf',z)
 assert d.textlength(txt,font=f)<w-52,(txt,d.textlength(txt,font=f))
 d.text((x,y),txt,font=f,fill=c)
for i,name in enumerate(('skin','frame')):
 x=w*i
 fig=Image.open(p/('alt-'+name+'.png')).convert('RGB')
 assert fig.size==(w,h)
 a.paste(fig,(x,140))
 d.rectangle((x,0,x+w,139),fill=ink)
 text(x+35,20,'SPARK-1   /   S46   •   SPLIT SUPPLY STUDY   /   '+str(i+1),23,'#FFAE76',True)
 text(x+33,62,['Sculpted wheel enclosures','Four side module envelopes'][i],43,white,True)
 j=h+140
 d.rectangle((x,j,x+w,j+3),fill='#D66930')
 text(x+35,j+21,['630 × 629.7 mm footprint','103.62 kg mass model'][i],29,ink,True)
 for t in range(5):
  d.rectangle((x+w-255+t*43.448,j+31,x+w-255+(t+1)*43.448,j+41),fill=blue if t%2==0 else '#C4D0DA')
 text(x+w-381,j+19,'250 mm',22,blue,True)
 for n,s in enumerate([['Mast tip 1,219.2 mm. Crown hardware 1,141.35 mm.','The vented lower doors and upper fastener seats remain.','CAD only. No service, motion or fabrication release.'],['One upper H20 study. Two traction modules on each side.','Teal volumes show catalog sizes. Harness routing is open.','Unselected. Electrical limits and braking remain unresolved.']][i]):text(x+35,j+78+n*39,s,23,blue if n<2 else '#983F18',n==2)
d.line((w,0,w,h+350),fill='#DADAD6',width=2)
a.save('illustration/S46-split.png')
a.thumbnail((874,720));a.save(p/'mini-split.png')

