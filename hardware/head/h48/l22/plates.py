from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
kind=sys.argv[1]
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
    title(x+n+19,y-12,'100 mm',23,navy,True)
d.rectangle((0,0,W-1,176),fill=navy)
title(62,34,'SPARK-1     /     L22     /     DIGITAL HARDWARE REVIEW',26,'#9cdfd3',True)
title(62,85,'Direct-seat head on the long-arm chassis'if body else 'The expressive head on a fixed tabletop mount',52,'white',True)
title(W-65,104,'01   /   02'if not body else '02   /   02',25,'#ffc186',True,'rt')
for j,n in enumerate(['Exterior','Covers hidden, parts in place']):
    x=W//2*j
    title(x+55,212,n,32,navy,True)
    bar(x+W//2-405,226,round((1598/1430 if body else 1280/553)*100))
    if body:layer(['paired','pairedopen'][j],x+30,278,1140,1598)
    else:layer(['detail','detailopen'][j],x+19,278,1262,1280)
if body:
    block(62,1924,'01','Head and chassis','The mast tip is 1,219 mm high.','The head uses a separate drive seat.')
    block(837,1924,'02','Tray and forearm','S44 trim and R47 cowl relief are shown.','Cable routing and fastener access remain open.')
    block(1610,1924,'03','Drive hardware','Caster sweeps and tool gauges are hidden.','Caster wheels still need a physical design.')
    title(65,2130,'Matched orthographic views. The gripper, actuator reserves, ribbed neck guard and front cable loop remain visible.',30)
else:
    block(56,1610,'01','Tapered crown panels','S04 color bands cross the actual panel seams.','The capped touch mast stays at its original height.')
    block(930,1610,'02','Amber iris and dark pupil','56 LEDs surround the camera and shutter.','The light is illustrative. The clear visor is modeled.')
    block(1800,1610,'03','Fixed service base','Six posts support the upper housing.','Green shapes show the cable clearance needed.')
    title(60,1860,'The physical 80 mm guard remains deeper than the S09 neck. A dark upper band separates it visually from the crown.',30)
d.rectangle((0,H-101,W-1,H-1),fill=navy)
title(60,H-67,'CAD STUDY     /     No powered motion, fabrication or handling release. Visible hardware includes dimensional reservations.',29,'white',True)
I.save('SPARK-1-L22-'+kind+'.png')
I.resize((960,int(H*960/W)),Image.Resampling.LANCZOS).save('thumb'+kind+'.png')
