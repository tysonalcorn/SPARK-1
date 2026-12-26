# SPDX-License-Identifier: MIT
"""Page layouts for current S44/L22 CAD. The optional S09 visual stays outside the engineering archive."""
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
    write(x+44,24,'SPARK-1     /     S44    +    L22      •      PARKED CAD',24,copper,True)
    write(x+43,70,s,51,paper,True)
def save(tag,pub=True):
    img.save((r if pub else p)/('L22-'+tag+'.png'))
    img.thumbnail((1320,900));img.save(p/('mini-'+tag+'.png'))
def view(tag):
    return Image.open(p/('final-'+tag+'.png')).convert('RGB')
a=view('skin');w,h=a.size
for tag in ['exterior','side','pair']:
    if tag=='side' and not (p/'final-side.png').is_file():continue
    if tag=='pair' and not (p/'final-frame.png').is_file():continue
    ispair=tag=='pair';side=tag=='side'
    figure=view('side')if side else a
    W,H=figure.size
    img=Image.new('RGB',(W*(1+ispair),H+372),paper);d=ImageDraw.Draw(img)
    img.paste(figure,(0,158))
    name(0,W,'Arm-side elevation'if side else 'Exterior')
    y=H+158
    write(42,y+29,'1,219.2 mm   /   48 in to mast tip',32,ink,True)
    bar(W-312,y+23,H/1450)
    write(42,y+89,'Two drive tire models. Four caster envelopes omitted.',27,blue)
    write(42,y+133,'Caster hardware and cable stowage remain open.',27,blue)
    write(42,y+173,'Digital fit only. No hardware or motion release.',22,brown,True)
    if ispair:
        b=view('frame'); assert b.size==a.size
        img.paste(b,(w,158));name(w,w,'Covers removed')
        write(w+42,y+29,'Same camera and scale',32,ink,True);bar(2*W-312,y+23,H/1450)
        write(w+42,y+89,'Teal sleeve and amber keepers show the battery study.',27,blue)
        write(w+42,y+133,'Arm, drive and connectors include fit envelopes.',27,blue)
        write(w+42,y+173,'1,964 CAD records. Capacity and service unverified.',22,brown,True)
        d.line((w,0,w,H+372),fill='#C4CED4',width=2)
    d.rectangle((0,y,img.width,y+4),fill=accent)
    save(tag)
if len(sys.argv)==2:quit()
ref=Image.open(sys.argv[2]).convert('RGB');assert ref.size==(2380,2135)
k=h/1450
# Use the 200 mm datum on the original sheet. Preserve all robot pixels, perspective and aspect.
old=ref.crop((3,242,1186,1916))
old=old.resize(tuple(round(x*k/1.30)for x in old.size),Image.Resampling.LANCZOS)
img=Image.new('RGB',(2*w,158+h+425),'#EFF0F2');d=ImageDraw.Draw(img)
name(0,w,'S09    /    Long-arm reference');name(w,w,'S44    /    Current exterior')
img.paste(a,(w,158));img.paste(old,((w-old.width)//2,158+round(102-(255-242)*k/1.30)))
write(881,195,'200 mm',25,ink,True)
y=158+h
d.rectangle((0,y,img.width,img.height),fill=paper)
d.rectangle((0,y,img.width,y+5),fill=accent)
d.line((w,0,w,y),fill='#BFCED7',width=2)
write(45,y+25,'S04 silhouette   /   S09 detail   /   Current LED ring and center camera',34,ink,True)
bar(2*w-320,y+15,k)
notes=[('01    Collar and dome','Navy sectors and the amber eye return. The dark 80 mm','guard remains full height to preserve the mechanical study.'),
('02    Shoulder and folded arm','A rounded shell replaces the square shoulder. The new','forearm cover retains access. Finger geometry is provisional.'),
('03    Front loop and hardware','The fascia and split cowl are modeled parts. The cable loop,','tray bracket and fasteners stay visible pending retention tests.'),
('04    Wheel pod coverage','The curved pods remain. The right opening shows the missing','caster hardware. Sweep volumes are omitted from this view.')]
for i,(t,l,m)in enumerate(notes):
    x=45+(i%2)*w;j=y+93+128*(i//2)
    write(x,j,t,29,brown,True,w-69);write(x,j+38,l,27,blue,False,w-66);write(x,j+73,m,27,blue,False,w-66)
write(45,y+364,'Matched three-quarter direction. Scale from each CAD view. Different poses and camera elevation limit exact overlay. Digital review only.',25,ink,True)
save('comparison',False)
