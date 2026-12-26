from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
kind=sys.argv[1]
body=kind=='Assembly'
W,H={'Assembly':(2340,2430),'Service':(2520,2290),'Table':(2280,1860)}[kind]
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
def begin(sub,headline,tail):
    d.rectangle((0,0,W,176),fill=navy)
    title(54,30,'SPARK-1      /      L24      /      '+sub,24,'#9cdfd3',True)
    title(54,83,headline,50,'white',True)
    title(W-52,98,tail,25,'#ffc186',True,'rt')
def footer(a,b):
    d.rectangle((0,H-176,W,H),fill='#e8efef')
    title(54,H-134,a,28,navy,True)
    title(54,H-83,b,25,ink)
if kind=='Assembly':
    begin('S45   +   G44     •     CHASSIS INTERFACE','A four-panel collar beneath the camera eye','PARKED   /   2,033 SOLIDS')
    for i,n in enumerate(['whole','inside']):
        x=34+i*1150
        title(x+18,213,'Exterior'if not i else 'Selected covers hidden',32,navy,True)
        bar(x+867,231,round(1680/1437*100))
        layer(n,x,274,1120,1680)
    block(52,2003,'01','Sight line','The amber iris surrounds the lens.','Its glow illustrates one LED state.')
    block(800,2003,'02','Fixed base, removable top','The waist measures 249 mm across.','Each upper panel slides along X.')
    block(1580,2003,'03','1,219 mm to the mast tip','The integrated fairing covers 476 mm','of the 873 mm retrieval lead.')
    footer('Both views use the same CAD, scale and lighting. The clearance gauges are omitted.','This S45 comparison retains the long arm and fixed tray. Drive, wiring, brake fit and independent support still need qualification.')
elif kind=='Table':
    begin('TABLETOP    •    STATIONARY TEST ARTICLE','The eye and antenna on a stationary support','NO YAW DRIVE   /   662 SOLIDS')
    for i,n in enumerate(['bench_skin','bench_open']):
        x=36+i*1118
        title(x+15,211,'Exterior'if not i else 'Shell and service covers hidden',32,navy,True)
        bar(x+730,225,round(1120/534*100))
        layer(n,x,266,1090,1120)
    block(50,1435,'01','Independent gaze','The iris and camera share the same','pivot. The glance is a CAD pose.')
    block(783,1435,'02','Rear cable route','A fixed cable gauge passes through','the plate. Slip-ring hardware is absent.')
    block(1521,1435,'03','300 mm square grid','The 3.713 kg module requires both','anchoring and independent restraint.')
    footer('The camera shutter, microphone mute and mast remain subject to separate physical checks.','Pitch and yaw stay locked. The grid and visible site screws only describe an interface. No lifting, power or installation release.')
elif kind=='Service':
    begin('GUARD   +   BRAKE     •     S45 INTERFACE','A side opening with the crown still seated','ENGINEERING STUDY   /   L24')
    title(54,211,'01   Upper panel geometry',33,navy,True)
    bar(810,228,round(1220/495*100))
    layer('close',36,280,1220,1186)
    title(1292,211,'02   Two front panels withdrawn',33,navy,True)
    bar(2050,228,round(1180/490*100))
    layer('service',1290,280,1180,855)
    title(1304,1190,'Two M4 screws retain each upper panel.',34,navy,True)
    title(1304,1250,'Four lower plinths stay behind the body ledges.',29)
    title(1304,1303,'128 small offsets cleared. Six of 32 larger shifts jammed.',29)
    title(1304,1356,'The lower hardware still needs workshop access.',29)
    title(56,1522,'03   Section through the rotary joint',34,navy,True)
    title(56,1584,'A fixed ridge leaves 1.00 mm beneath the crown.',29)
    title(56,1634,'The 1.6 mm probe reaches the clamp at 0.65 mm extra lift.',29)
    title(56,1711,'The new lips overlap by 4.9 mm. Their calculated impact',29)
    title(56,1761,'stress rules out using them as an independent catch.',29)
    for i,(c,label)in enumerate([('#D67431','Steel shaft and alloy clamp'),('#138783','Holding brake envelope'),('#233E6C','Motor envelope'),('#B84136','Electrical route gauges')]):
        x=60+(i%2)*626;y=1884+(i//2)*77
        d.rounded_rectangle((x,y,x+38,y+38),radius=8,fill=c)
        title(x+56,y+3,label,26,navy,True)
    layer('section',1475,1440,680,641)
    title(2193,1605,'Section',27,navy,True)
    d.line((2195,1695,2374,1695),fill=navy,width=6)
    title(2194,1724,'50 mm',24,navy,True)
    footer('The 4 N·m brake requires factory conditioning. Shock loads reach 19.8 N·m in the adverse model.','The section shows a stationary cut through the candidate stack. Supplier envelopes and cable gauges need physical confirmation.')
I.save('SPARK-1-L24-'+kind+'.png',optimize=False)
