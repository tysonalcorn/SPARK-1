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
if kind=='Detail':
    d.rectangle((0,0,W-1,176),fill=navy)
    title(62,34,'SPARK-1     /     L23     /     OPTICS AND SERVICE',26,'#9cdfd3',True)
    title(62,85,'One pupil, two axes of gaze',52,'white',True)
    title(W-65,104,'03   /   03',25,'#ffc186',True,'rt')
    for j,n in enumerate(['neutral','glance']):
        x=55+895*j
        title(x,220,'Centred'if j==0 else '10° toward −Y, 10° up',30,navy,True)
        layer(n,x,285,870,750)
    title(1880,297,'Inside the eye',38,navy,True)
    for j,line in enumerate(['A 56-LED annular iris surrounds','the camera. The shutter sits at','the pupil, separate from the diffuser.','','Both views use the same lens and','scale. Glance is a kinematic pose.','The moving cable, linkage and','optical field still need validation.','','Amber light illustrates the design.','Privacy and exposure are untested.']):title(1880,400+49*j,line,31)
    bar(1880,995,round(870/219*100))
    layer('neck',55,1080,1610,776)
    title(1755,1120,'The guard stays in place',37,navy,True)
    for j,line in enumerate(['The profile narrows from Ø299 to','Ø243 mm. A Ø274.4 mm lip follows','the crown with 2.3 mm nominal','clearance to its flat underside.','','Four sections overlap at their edges.','Eight recessed M4 screws replace','the projecting ears. The guard still','sits higher than the S09 reference.','','A direct pull hits a crown screw.','Service remains restricted.']):title(1755,1210+49*j,line,31)
    bar(58,1900,round(1610/374*100))
else:
    d.rectangle((0,0,W-1,176),fill=navy)
    title(62,34,'SPARK-1     /     L23     /     DIGITAL HARDWARE REVIEW',26,'#9cdfd3',True)
    title(62,85,'The guarded head on the S44 chassis'if body else 'A narrower neck for the expressive head',52,'white',True)
    title(W-65,104,'01   /   03'if not body else '02   /   03',25,'#ffc186',True,'rt')
    for j,n in enumerate(['Exterior','Covers hidden, parts in place']):
        x=W//2*j
        title(x+55,212,n,32,navy,True)
        bar(x+W//2-460,226,round((1598/1430 if body else 1262/524)*100))
        if body:layer(['paired','pairedopen'][j],x+30,278,1113,1598)
        else:layer(['detail','detailopen'][j],x+19,278,1262,1262)
    if body:
        block(62,1924,'01','Head and chassis','The mast reaches Z1,219 mm.','The yaw motor and bearing are envelopes.')
        block(837,1924,'02','Tray and forearm','S44 trim and cowl relief are visible.','Cable routing and fastener access remain open.')
        block(1610,1924,'03','Drive hardware','Caster sweeps and tool gauges are hidden.','Caster wheels still need a physical design.')
        title(65,2130,'Matched orthographic views. The gripper, actuator reserves, split neck guard and front cable loop remain visible.',30)
    else:
        block(56,1610,'01','S04 crown colors','Orange tapers frame the navy crown sectors.','The new waist measures 243 mm across.')
        block(930,1610,'02','Amber iris and dark pupil','56 LEDs surround the camera and shutter.','The light is illustrative. The clear visor is modeled.')
        block(1800,1610,'03','Fixed service base','The two bench leads now exit at the rear.','Mint marks the connector clearance.')
        title(60,1860,'The four overlapping guards keep 84.4 mm of height. The upper opening and retention still require physical tests.',30)
d.rectangle((0,H-101,W-1,H-1),fill=navy)
title(60,H-67,'CAD STUDY     /     No powered motion, fabrication or handling release. Visible hardware includes dimensional reservations.',29,'white',True)
I.save('SPARK-1-L23-'+kind+'.png')
I.resize((960,int(H*960/W)),Image.Resampling.LANCZOS).save('thumb'+kind+'.png')
