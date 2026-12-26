# SPDX-License-Identifier: MIT
"""Page layouts for current S45/L22 CAD. The optional S09 visual stays outside the engineering archive."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
p=Path(sys.argv[1]);r=Path('results')
ink='#12283F';brown='#9E431C';paper='#F9F8F3';blue='#33546C';copper='#FFA45C';accent='#D6621F'
def write(x,y,s,px,col=ink,b=False,maxw=None):
    f=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',px)
    assert d.textlength(s,font=f)<(maxw or img.width-x-7),(s,d.textlength(s,font=f))
    d.text((x,y),s,font=f,fill=col)
def bar(x,y,k):
    for i in range(5):d.rectangle((x+round(50*i*k),y+36,x+round(50*(i+1)*k),y+47),fill=blue if i%2==0 else '#B0B9C1')
    write(x+75,y,'250 mm',23,blue,True)
def name(x,w,s):
    d.rectangle((x,0,x+w,158),fill=ink)
    write(x+44,24,'SPARK-1     /     S45     /     G44 ARM + L22 EYE      •      PARKED CAD',24,copper,True)
    write(x+43,70,s,51,paper,True)
def save(tag,pub=True):
    img.save((r if pub else p)/('S45-'+tag+'.png'))
    img.thumbnail((1320,900));img.save(p/('mini-'+tag+'.png'))
def view(tag):
    return Image.open(p/('final-'+tag+'.png')).convert('RGB')
a=view('skin');w,h=a.size
def mark(head,pos,extra,sub):
    global img,d
    for i,tag in enumerate(pos):
        if not (p/('final-'+tag+'.png')).is_file():return
        fig=view(tag)
        if i==0:
            W,H=fig.size;img=Image.new('RGB',(W*len(pos),H+398),paper);d=ImageDraw.Draw(img)
        img.paste(fig,(i*w,158))
        name(i*W,W,head[i])
        y=H+158;x=i*w+42
        write(x,y+26,extra[i],31,ink,True,w-385)
        bar((i+1)*W-330,y+22,H/1450)
        for j,t in enumerate(sub[i]):
            write(x,y+85+j*41,t,26 if j<2 else 23,blue if j<2 else brown,j==2,w-82)
        if i:d.line((i*w,0,i*w,H+398),fill='#C4CED4',width=2)
    d.rectangle((0,y,img.width,y+4),fill=accent)
    save('pair' if 'frame' in pos else ('profile' if 'rear'in pos else 'exterior'))
aside=['Four panel flares frame the original neck guard.','The cable cover preserves the full parked lead and all five bends.','Passive caster study only. No braking or motion approval.']
cover='1,219.2 mm   /   48 in to mast tip'
mark(['Exterior'],['skin'],[cover],[aside])
mark(['Exterior','Chassis and mechanisms'],['skin','frame'],[cover,'605 deep × 629.7 wide   /   mm'],[aside,[
    'The jaw, actuator and battery models include sizing envelopes.',
    'The exposed view hides shell and trim. Some parts lack mounts.',
    'Same camera and scale. Service and clearance remain under review.']])
mark(['Arm-side elevation','Rear quarter'],['side','rear'],['605 mm deep    /    629.7 mm wide','1,141.35 mm to crown hardware'],[[
    'The enlarged elbow and relieved gripper are shown parked.',
    'The exposed lead remains accessible at the front of the cover.',
    '48 in overall. Jaw capture and independent fall arrest remain open.'],[
    'Four flared torso panels frame the dark 80 mm guard.',
    'The caster study uses four 100 mm wheels under the curved pods.',
    'Tire and fork internals are simplified. Supports and drive unqualified.']])
if len(sys.argv)==2:quit()
ref=Image.open(sys.argv[2]).convert('RGB');assert ref.size==(2380,2135)
k=h/1450
# Use the 200 mm datum on the original sheet. Preserve all robot pixels, perspective and aspect.
old=ref.crop((3,242,1186,1916))
old=old.resize(tuple(round(x*k/1.30)for x in old.size),Image.Resampling.LANCZOS)
img=Image.new('RGB',(2*w,158+h+425),'#EFF0F2');d=ImageDraw.Draw(img)
name(0,w,'S09    /    Long-arm reference');name(w,w,'S45    /    Current exterior')
img.paste(a,(w,158));img.paste(old,((w-old.width)//2,158+round(102-(255-242)*k/1.30)))
write(881,195,'200 mm',25,ink,True)
y=158+h
d.rectangle((0,y,img.width,img.height),fill=paper)
d.rectangle((0,y,img.width,y+5),fill=accent)
d.line((w,0,w,y),fill='#BFCED7',width=2)
write(45,y+25,'S04 silhouette   /   S09 detail   /   Current LED ring and center camera',34,ink,True)
bar(2*w-320,y+15,k)
notes=[('01    Collar and dome','Four flared body panels frame the fixed guard. The segmented','dome and amber LED ring surround a central camera.'),
('02    Shoulder and folded arm','The rounded shoulder leads into a larger elbow, a split cuff','and an offset grip. The jaw profile is a sizing model.'),
('03    Front loop and hardware','The cable cover encloses 476 mm of the parked lead. A tray','return wraps the side bracket. Three front driver paths clear.'),
('04    Caster and pod coverage','Four unbraked caster models replace the clearance cylinders.','Tire swing clears the pods. Tool access needs the panels off.')]
for i,(t,l,m)in enumerate(notes):
    x=45+(i%2)*w;j=y+93+128*(i//2)
    write(x,j,t,29,brown,True,w-69);write(x,j+38,l,27,blue,False,w-66);write(x,j+73,m,27,blue,False,w-66)
write(45,y+364,'Matched three-quarter direction. Scale from each CAD view. Different poses and camera elevation limit exact overlay. Digital review only.',25,ink,True)
save('comparison',False)
