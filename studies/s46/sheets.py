# SPDX-License-Identifier: MIT
"""Page layouts for current S46 CAD. The optional S09 visual stays outside the engineering archive."""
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
    write(x+44,24,'SPARK-1     /     S46     /     L24 + G46      •      PARKED CAD',24,copper,True)
    write(x+43,70,s,51,paper,True)
def save(tag,pub=True):
    img.save((r if pub else p)/('S46-'+tag+'.png'))
    img.thumbnail((890,680));img.save(p/('mini-'+tag+'.png'))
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
aside=['Tapered guard, curved jaws and vented wheel enclosures.','Crown hardware at 1,141.35 mm. The mast adds 77.85 mm.','Research CAD only. Support, drive and service remain on hold.']
cover='1,219.2 mm   /   48 in to mast tip'
mark(['Exterior'],['skin'],[cover],[aside])
mark(['Exterior','Chassis and mechanisms'],['skin','frame'],[cover,'630 mm deep    ×    629.7 mm wide'],[aside,[
'Same camera. Outer panels and trim removed for inspection.',
'Four wheel envelopes. H20 serves the upper equipment only.',
'Traction supply and independent restraint are unresolved.'
]])
mark(['Arm side','Rear service side'],['side','rear'],['1,141.35 mm to crown hardware','378 mm between axle centres'],[[
'The two-piece cover retains the full 873 mm parked lead.',
'The fixed tray and curved grip remain visible.',
'Cable withdrawal and the moving arm are unqualified.'
],[
'Vented pod returns wrap around both rear treads.',
'Each side has three separate captive panels.',
'Parked fit only. The second supply is a separate study.'
]])
