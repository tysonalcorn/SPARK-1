"""Run from studies/s43 of the frozen S43 archive. First argument is the followup output directory, second is exact L21 ZIP."""
from render import *
folder=Path(sys.argv[1]);f=Path(sys.argv[2])
assert h(f)=='de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86'
z=zipfile.ZipFile(f)
with zipfile.ZipFile(io.BytesIO(z.read('integration.zip')))as b:
    q=readorder(io.BytesIO(z.read('integration.zip')))
p=readorder(D/'paired-body.zip')
G={r['id']:r['group'] for r in table(z,'mass.csv')}
L={k:v for k,v in p.items()if k.startswith(('S43-','L20-lower_bar','L20-lower_M5','L20-stay'))or k=='L20-base'or '-U24_neck'in k}
R={k:v for k,v in q.items()if k.startswith(('spine','tie_M5_','stay_'))or k=='base'or '-U24_neck'in k}
assert len(R)==23 and len(L)==39,(len(L),len(R))
def shade(k):
    if 'M5'in k or 'S43-pin'in k:return 0xee7f29
    if 'spine'in k or k.endswith('base'):return 0x047e80
    if 'bridge'in k or 'lower_bar'in k:return 0x263f58
    return 0x90a4b4
im=Image.new('RGB',(1760,1110),'#f1f5f5');d=ImageDraw.Draw(im)
text(d,50,32,'SPARK-1    /    S43     +     L21      •      SEPARATE CAD STUDIES',23,True,'#057878')
text(d,50,85,'How the neck meets the posts',47,True)
text(d,50,156,'Common projection from below. Drive, outer covers and posts hidden. Fasteners shown in orange.',25)
for j,(set1,title,cap)in enumerate([(L,'01   /   Stepped crossmembers','S43   •   Two bridges and tapped shoes'),(R,'02   /   Direct seat','L21   •   Revised rails with six plate screws')]):
    view=draw(set1,[1,-.45,-1.33],[0,0,897],2.25,870,670,shade)
    im.paste(view,(10+j*870,258))
    text(d,54+j*864,215,title,28,True)
    text(d,54+j*864,911,cap,24)
d.line([880,227,880,955],fill='#b8c5c5',width=2)
text(d,52,978,'Receiver, stays and hardware shown. Full upper estimate before L21 lead allowance falls from 9.928 to 7.170 kg.',24,True)
text(d,52,1039,'Both designs require independent retention, fastener qualification and load tests. No physical release.',23,False,'#8b3b11')
im.save(folder/'mounts.png')
im.resize((792,500)).save(folder.parent/'work/supp.png')

