from core import *
import subprocess,tempfile,ctypes,numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
D=unpack("head")
s=Path('raster.cpp').read_bytes()
c=Path('colors.csv').read_bytes()
with tempfile.TemporaryDirectory()as t:
    path=Path(t)/'project.cpp'
    path.write_bytes(s)
    subprocess.check_call(['g++','-shared','-O3','-std=c++17','-fPIC',str(path),'-o',t+'/project.so'])
    lib=ctypes.CDLL(t+'/project.so')
I,P=ctypes.c_int,ctypes.c_void_p
lib.fill_mesh.argtypes=[I,I,I,P,I,P,P]
lib.fill_mesh.restype=None
color={r['id']:int(r['sRGB'],16)for r in csv.DictReader(io.StringIO(c.decode()))}
roles={r['id']:r['group']for r in csv.DictReader(open('mass.csv'))}
def tint(k):
    if k=='QTR_A_133_25N':return 0xee8c34
    if k=='CRBF5515ATUU':return 0x157b82
    if k=='square':return 0xa36e35
    if k=='grid_54638':return 0x48667a
    if k.startswith(('ME','tab','rotor_skirt')):return 0x863f7c
    if k.startswith(('upper','lower','termination','phase')):return 0x28a982
    if k=='site_boundary':return 0xbac4c9
    if k in roles and roles[k] not in ('guard','upper'):
        if 'M4' in k or 'M5' in k or 'M8' in k:return 0x42546a
        if roles[k].startswith('spinning'):return 0xeaba62
        if k in ['base','stator_seat']:return 0x3687b2
        if roles[k].startswith('bench'):return 0x61788c
        return 0x729baa
    if 'opal' in k:return 0xffc644
    if k in color:return color[k]
    if k.startswith('N9_'):return 0x203e59
    return 0x9eb0ba
def draw(items,v,c,scale,w,h):
    scale*=2; w*=2;h*=2
    e=np.asarray(v,float);e/=np.linalg.norm(e)
    a=np.cross((0,0,1),e);a/=np.linalg.norm(a)
    mat=np.array([a,np.cross(a,e),e],dtype='f').T*scale
    b=np.full((h,w),-1e6,dtype='f');px=np.zeros((h,w,3),dtype='uint8')
    for k,q in items.items():
        if k=='H9_GL_guard_PC':continue
        verts,idx=q.tessellate(.12,.24)
        if not len(idx):continue
        pos=(np.asarray([u.toTuple()for u in verts])-np.asarray(c))@mat+[w/2,h/2,0]
        triangles=np.ascontiguousarray(pos[np.asarray(idx)],dtype='f')
        lib.fill_mesh(len(idx),w,h,triangles.ctypes.data,tint(k),b.ctypes.data,px.ctypes.data)
    m=b>-9e5;px[~m]=[241,245,245]
    return Image.fromarray(px).resize((w//2,h//2),Image.Resampling.LANCZOS)
B=Image.new('RGB',(2400,1620),'white');d=ImageDraw.Draw(B)
def t(x,y,label,size=28,bold=False,ink='#122c44'):
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if bold else '')+'.ttf',size)
    d.text((x,y),label,font=font,fill=ink)
    assert d.textbbox((x,y),label,font=font)[2]<2395
t(60,36,'SPARK-1      /      L21      •      ENGINEERING REVIEW',26,True,'#177078')
t(60,84,'A lower drive seat and a wired path through the neck',51,True)
t(60,180,'01    Parked head on the revised S43 rails',32,True)
t(1250,180,'02    Cutaway with rotary interface',32,True)
B.paste(draw(D,[1,-.43,.18],[0,0,1032],2.37,1130,1200),(60,245))
W=dict(zip(Path('wire.txt').read_text().splitlines(),cq.Shape.importBrep('wire.brep').Solids(),strict=True))
E={}
for k,q in D.items():
    if roles[k] in ('upper','guard','collar foot','support') or k=='crown':continue
    if bb(q)[0]>-.01:continue
    p=q.intersect(box(-115,0,-115,115,759,991))
    if p.Solids():E[k]=p
B.paste(draw(E|W,[1,-.17,.22],[0,0,864],3.34,1080,887),(1250,245))
t(1250,1154,'Teal    IKO bearing      /      Orange    Ø133 motor',27,True,'#15646d')
t(1250,1201,'Violet    Gigabit ring      /      Green    Cable gauges',27,True,'#78396a')
t(1250,1264,'The section hides the guard, crown and side supports.',25)
t(1250,1306,'The three catalog parts are dimensional envelopes.',25)
t(1250,1348,'The left view omits the clear eye shield for visibility.',25)
for x,n in [(90,237),(1260,334)]:
    d.line((x,1457,x+n,1457),fill='#122c44',width=5)
    t(x+n+20,1436,'100 mm',25,True)
d.rectangle((0,1510,2399,1619),fill='#122c44')
t(60,1540,'CAD ONLY     /     Drive, grounding, retention and load paths still require qualification',31,True,'white')
B.save('SPARK-1-L21.png')
B.resize((1080,729)).save('thumb.png')
D=unpack("desk")
B=Image.new('RGB',(2400,1620),'white');d=ImageDraw.Draw(B)
t(60,36,'SPARK-1      /      L21      •      SEPARATE TABLETOP STUDY',26,True,'#177078')
t(60,84,'Build the eye and head on a fixed plate',52,True)
t(60,180,'01    Direct attachment to an M6 grid',32,True)
t(1250,180,'02    Before the crown goes on',32,True)
B.paste(draw(D,[1,-.61,.33],[0,0,1062],2.56,1130,1200),(60,245))
E={k:q for k,q in D.items()if k=='square' or k.startswith('plate_M6')}
B.paste(draw(E,[.45,-.7,1.25],[0,0,974],6.8,1080,858),(1250,245))
t(1250,1130,'101.6 × 101.6 × 12.7 mm adapter',33,True,'#98601f')
t(1250,1190,'Four recessed M6 screws on a 75 mm square.',28)
t(1250,1240,'Six M4 tapped holes on a 60 mm circle.',28)
t(1250,1310,'The board needs a separately verified foundation.',25)
t(1250,1350,'The clear eye shield and worktop are hidden.',25)
for x,n,scale in [(90,256,'100 mm'),(1260,340,'50 mm')]:
    d.line((x,1457,x+n,1457),fill='#122c44',width=5)
    t(x+n+20,1436,scale,25,True)
d.rectangle((0,1510,2399,1619),fill='#122c44')
t(60,1540,'CAD ONLY     /     Tabletop assembly excludes the motor, rotary unit, body and arm',32,True,'white')
B.save('SPARK-1-L21-desk.png')
B.resize((1080,729)).save('thumbD.png')
