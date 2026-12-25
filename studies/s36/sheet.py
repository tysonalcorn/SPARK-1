"""Pair actual orthographic renders. Same 1510 mm field and camera."""
from PIL import Image,ImageDraw,ImageFont
import sys
from pathlib import Path
D=Path(__file__).resolve().parent/'results'
lab=Path(sys.argv[1])
ink='#102C46'
sub='#3B576B'
orange='#E16B29'
paper='#F6F7F5'
im=Image.new('RGB',(1920,1626),paper)
g=ImageDraw.Draw(im)
def text(x,y,t,sz,col=ink,b=False):
    font=ImageFont.truetype('DejaVuSans-Bold.ttf'if b else'DejaVuSans.ttf',sz)
    assert font.getlength(t)<1920-x-12
    g.text((x,y),t,font=font,fill=col)
g.rectangle((0,0,1920,138),ink)
g.rectangle((0,132,1920,138),orange)
text(42,18,'SPARK-1    /    S36',26,'#FFAD59',True)
text(42,58,'Fixed-pack chassis study',48,'white',True)
text(1024,28,'1,219.2 mm to mast   •   630 mm long   •   629.7 mm wide',27,'white',True)
text(1024,76,'Parked CAD envelopes    /    Identical orthographic projection',23,'#CFDDE9')
for x,slug,cap in [(0,'shell','01     Exterior'),(960,'core','02     Covers hidden')]:
    a=Image.open(lab/(slug+'.png')).convert('RGB')
    assert a.size==(960,1320)
    im.paste(a,(x,139))
    text(x+30,161,cap,29,'white',True)
    p=x+36
    d=round(1320*200/1510)
    g.line((p,1416,p+d,1416),fill=ink,width=5)
    for i in [p,p+d]:
        g.line((i,1406,i,1425),fill=ink,width=4)
    text(p,1368,'200 mm',24,ink,True)
g.line((960,139,960,1458),fill=paper,width=4)
text(42,1488,'Digital fit only',28,ink,True)
text(42,1536,'Amber iris and painted trim illustrate appearance.',23,sub)
text(42,1574,'G37 wheel volumes are gauges. Caster sweep volumes are hidden.',23,sub)
text(1000,1488,'Orange block shows the 300 × 171 × 144 mm pack envelope.',24,ink,True)
text(1000,1536,'The pack requires top access before the electronics are installed.',23,sub)
text(1000,1574,'External restraint, cabling, brakes and motion remain unqualified.',23,sub)
im.save(D/'pair.jpg',quality=94,subsampling=0)
for slug in ('shell','core'):
    Image.open(lab/(slug+'.png')).convert('RGB').save(D/(slug+'.jpg'),quality=95,subsampling=0)
im.thumbnail((960,820))
im.save(lab/'proof.jpg',quality=90)
