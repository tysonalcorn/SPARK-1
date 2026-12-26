from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
kind='S45'
body=kind=='Assembly'
W,H=(2070,1980)
background='#fcfcfa';navy='#142741';ink='#23384d';teal='#0b726c'
I=Image.new('RGB',(W,H),background)
d=ImageDraw.Draw(I)
def title(x,y,s,z=29,col=ink,b=False,anchor='lt'):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',z)
    assert d.textbbox((x,y),s,font=f,anchor=anchor)[2]<W,(s,x)
    d.text((x,y),s,font=f,fill=col,anchor=anchor)
def block(x,y,num,h,s,t):
    d.rounded_rectangle((x,y,x+58,y+50),radius=10,fill=navy)
    title(x+29,y+24,num,25,'white',True,'mm');title(x+76,y+4,h,32,navy,True)
    title(x+2,y+76,s,26);title(x+2,y+118,t,26)
def layer(n,x,y,w,h):
    # Native Cycles framebuffer. Spatial integration suppresses path-tracing noise in smooth regions.
    import numpy as np
    from scipy.ndimage import gaussian_filter
    a=np.asarray(Image.open(n+'.png').convert('RGB'),dtype='f')
    b=gaussian_filter(a,(1.05,1.05,0))
    guide=.24*b[:,:,0]+.61*b[:,:,1]+.15*b[:,:,2]
    energy=np.sqrt(sum(u*u for u in np.gradient(guide)))
    v=gaussian_filter(energy,(1.15,1.15))
    u=np.minimum(1,np.maximum(.05,(v-3.5)/13))[:,:,None]
    c=gaussian_filter(a,(1.32,1.32,0))*(1-u)+u*(a*.76+b*.24)
    q=Image.fromarray(c.clip(0,255).astype('uint8'))
    I.paste(q.resize((w,h),Image.Resampling.LANCZOS),(x,y))
def bar(x,y,n):
    d.line((x,y,x+n,y),fill=navy,width=6)
    for j in [x,x+n]:d.line((j,y-9,j,y+9),fill=navy,width=3)
    title(x+n+19,y-12,'100 mm',23,navy,True)
d.rectangle((0,0,W-1,164),fill=navy)
title(55,28,'SPARK-1     /     L23 + S45     /     SERVICE STUDY',26,'#9cdfd3',True)
title(55,78,'The retrieval cable keeps its original route',48,'white',True)
for j,name in enumerate(['bay45','bay45open']):
    x=42+j*1013
    title(x,207,'Parked cover' if j==0 else 'With the cover layer hidden',30,navy,True)
    bar(x+645,219,round(972/539*100))
    layer(name,x,277,972,784)
title(51,1110,'The 873 mm cable stays connected to its parked carrier. The isolated working end, saddle and exposed loop remain in place.',27)
title(51,1160,'The new shell wraps 476 mm of the existing route. Its nominal wall clearance is 8.2 mm. Retraction and flex life need testing.',27)
layer('neck',42,1260,1118,539)
title(1220,1270,'The neck has its own wiring',32,navy,True)
for j,line in enumerate(['The vehicle lead passes through the spindle.', 'The bench leads exit toward the rear.','','Eight recessed screws fasten the four guard','sectors. A straight pull catches on the crown.','The upper body ledges also obstruct removal.','','Leave the head parked and supported.','Remove neither cover on an operating unit.']):title(1220,1352+j*48,line,29)
bar(50,1830,round(1118/374*100))
d.rectangle((0,H-95,W-1,H-1),fill=navy)
title(60,H-63,'CAD STUDY     /     Illustrated service sequence only. No physical release.',28,'white',True)
I.save('SPARK-1-L23-Route.png')
I.resize((860,int(H*860/W)),Image.Resampling.LANCZOS).save('thumbRoute.png')
