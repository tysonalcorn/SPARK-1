from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
kind='Optics'
body=kind=='Assembly'
W,H=(2400,2300) if body else (2600,2060)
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
    title(x+n+19,y-12,'50 mm',23,navy,True)
W,H=2310,1340
I=Image.new('RGB',(W,H),background);d=ImageDraw.Draw(I)
d.rectangle((0,0,W-1,163),fill=navy)
title(60,37,'SPARK-1     /     L22     /     OPTICAL DETAIL',26,'#9cdfd3',True)
title(60,86,'The lens sits inside the moving amber iris',48,'white',True)
title(60,201,'Pupil and shutter',35,navy,True)
title(1488,201,'Left cheek and crown',35,navy,True)
layer('eye',60,265,820,820);layer('cheek',1488,265,760,760)
def lead(p,x,y,h,label):
    d.line([p,(889,y+15),(x-12,y+15)],fill='white',width=7)
    d.line([p,(889,y+15),(x-12,y+15)],fill=teal,width=3)
    u,v=p;d.ellipse((u-9,v-9,u+9,v+9),fill=teal,outline='white',width=3)
    title(x,y,h,26,navy,True)
    title(x,y+43,label,23)
lead((535,624),933,328,'Mechanical shutter','The orange disc is parked open.')
lead((485,676),933,491,'Camera lens','The iris and lens move together.')
lead((619,711),933,689,'Annular diffuser','Two LED rows sit behind it.')
lead((498,758),933,874,'Camera power lamps','Verify a hardware-linked indication.')
bar(88,1130,216)
title(1490,1071,'Three light bars fit the round cheek pod.',26,navy,True)
title(1490,1122,'The other side carries the physical switch.',25)
title(88,1193,'The two views use different scales.',24)
d.rectangle((0,1237,W-1,H),fill=navy)
title(60,1276,'CAD ONLY     /     Lighting is illustrative. Shutter opacity, flare, glare, banding and image quality require testing.',28,'white',True)
I.save('SPARK-1-L22-Optics.png')
I.resize((1060,615),Image.Resampling.LANCZOS).save('thumbOptics.png')
