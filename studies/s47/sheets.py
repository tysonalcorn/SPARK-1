# SPDX-License-Identifier: MIT
"""Page layouts for current S47 CAD. The optional S09 visual stays outside the engineering archive."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
p=Path(sys.argv[1]);r=Path("illustration")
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
    write(x+44,24,'SPARK-1     /     S47     /     L25  /  90 mm      •      PARKED CAD',24,copper,True)
    write(x+43,70,s,51,paper,True)
def save(tag,pub=True):
    if not (r/("S47-"+tag+".png")).exists():img.save((r if pub else p)/('S47-'+tag+'.png'))
    img.thumbnail((890,680));img.save(p/('mini-'+tag+'.png'))
def view(tag):
    return Image.open(p/(tag+'.png')).convert('RGB')
a=view('alt-skin');w,h=a.size
def mark(label,head,pos,extra,sub):
    global img,d
    if (r/("S47-"+label+".png")).exists():return
    for i,tag in enumerate(pos):
        if not (p/(tag+'.png')).is_file():return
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
    save(label)

base='1,219.2 mm to mast    /    1,141.35 mm to crown'
narrow=['629.7 mm wide   •   630 mm deep   •   104.50 kg modeled with load',
'New collar leaves, a longer cable return and the 90 mm shoulder.',
'Parked geometry only. Controller relocation is a separate trial.']
wide=['714.4 mm wide   •   630 mm deep   •   107.05 kg modeled with load',
'Two 48 V pack envelopes. Additional stops behind vented panels.',
'Alternative only. No change to the approved width.']
core=['Skin and trim removed. Same scale, orientation and camera.',
'Four drive gauges. No credited backup roller or independent arrest.',
'Assembly, charging, field use and powered motion remain on hold.']
mark('exterior',['Primary exterior'],['alt-skin'],[base],[narrow])
mark('pair',['Primary exterior','Inside the narrow body'],['alt-skin','alt-frame'],[base,'Early assembly   /   covers off'],[narrow,core])
mark('profile',['Arm and tray','Rear body and service panels'],['alt-side','alt-rear'],['Primary profile   /   629.7 mm wide','Primary rear   /   covers in place'],[narrow,['Collar service panels retain the original four-quadrant layout.','Panel fasteners and the protected cable remain visible.','Access depends on installation order. No motion or release.']])
mark('compare',['Primary   /   629.7 mm','Alternative   /   714.4 mm'],['alt-skin','final-skin'],['91.55 mm per side if centered','49.20 mm per side if centered'],[['812.8 mm straight opening. Center on the body envelope.','The arm side limits clearance to 59.7 mm on the drive centerline.','Static projection. Moving door leaves and steering need room.'],['The two side bays consume another 84.7 mm of total width.','At 10 degrees of yaw only 6.4 mm remains on the drive centerline.','The wider body and drive are unapproved engineering alternatives.']])
mark('wide',['Wider study   /   exterior','Wider study   /   structure'],['final-skin','final-frame'],[base,'48 V layout   /   service covers removed'],[wide,core])
mark('wide-profile',['Wider study   /   arm side','Wider study   /   rear'],['final-side','final-rear'],['Alternative body   /   714.4 mm wide','Alternative body   /   covers fitted'],[wide,wide])

