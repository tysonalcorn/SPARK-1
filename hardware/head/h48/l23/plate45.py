from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
kind='S45'
body=kind=='Assembly'
W,H=(2520,2570)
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
d.rectangle((0,0,W-1,180),fill=navy)
title(62,33,'SPARK-1     /     L23   +   S45   +   G44     /     INTEGRATION REVIEW',25,'#9cdfd3',True)
title(62,85,'A narrower neck and a covered service cable',52,'white',True)
title(W-64,103,'PARKED    /    2,013 SOLIDS',24,'#ffc186',True,'rt')
for i,n in enumerate(['result','resultopen']):
    x=35+i*1251
    title(x+22,224,'Exterior' if not i else 'Cover layers hidden for inspection',32,navy,True)
    bar(x+927,237,round(1640/1430*100))
    layer(n,x,280,1200,1640)
block(60,1970,'01','Crown and gaze','The 56-LED iris surrounds a real camera seat.','The glow illustrates a possible lamp state.')
block(900,1970,'02','Collar and shoulder','Four overlapping shields taper to Ø243 mm.','The shoulder still limits removal in place.')
block(1740,1970,'03','Cable and base','The service cover wraps 476 mm of cable.','Caster studies retain the load-bearing gaps.')
title(60,2200,'Both views show the same parked hardware at the same scale. The cover hides the return bend and leaves the working end exposed.',29)
title(60,2260,'The mast reaches Z1,219 mm. The motor and caster shapes are engineering envelopes. The drive, holding brake and wiring remain open.',29)
title(60,2320,'The separation gauge and dummy plug are omitted. The mounted tray, protective shrouds, fasteners and service cable remain in the model.',29)
d.rectangle((0,H-101,W-1,H-1),fill=navy)
title(60,H-67,'CAD STUDY     /     A visibility change does not demonstrate removal. No handling, fabrication, recording or powered use.',29,'white',True)
I.save('SPARK-1-L23-S45.png')
I.resize((920,int(H*920/W)),Image.Resampling.LANCZOS).save('thumbS45.png')
