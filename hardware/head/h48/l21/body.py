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
palette={r['id']:int(r['rgb'],16)for r in csv.DictReader(open('palette.csv'))}
def tint(k):
    if k.startswith('stay_M5'):return 0xf5863a
    if k.startswith('tie_M5'):return 0x14735b
    if '-U24_neck' in k:return 0x833b71
    if k.split('-',1)[0].isdigit():return palette.get(k.split('-',1)[1],0x90a5b4)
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

F={k:q for k,q in unpack('S43').items()if not k.startswith(('L20-','S43-'))}
assert len(F|D)==1962
export('integration',F|D)
t(60,36,'SPARK-1      /      S43 + L21      •      FIT STUDY',26,True,'#177078')
t(60,84,'Head and shoulder clearance on the parked chassis',51,True)
t(60,180,'01    Fixed body and stowed arm',32,True)
t(1250,180,'02    Three attachment stages',32,True)
B.paste(draw(F|D,[1,-.48,.16],[0,0,609.6],.9,1130,1200),(60,245))
E={k:q for k,q in (F|D).items() if roles.get(k,'') in ('support','collar foot','bridge') or '-U24_neck' in k}
B.paste(draw(E,[.75,-.25,1.7],[0,0,900],3.0,1080,790),(1250,245))
t(1250,1070,'1    Four stay screws enter underneath each rail pair.',27,True,'#b25811')
t(1250,1125,'2    Six inherited screws locate the rails on the posts.',27,True,'#80396a')
t(1250,1180,'3    Six M5 screws secure the round plate from above.',27,True,'#14735b')
t(1250,1270,'The right view isolates the fasteners before the drive.',25)
t(1250,1314,'The left view uses the full S43 body with the L21 head.',25)
t(1250,1358,'The mast reaches Z 1,219.2 mm. Clear eye cover hidden.',25)
for x,n,scale in [(90,225,'250 mm'),(1260,300,'100 mm')]:
    d.line((x,1457,x+n,1457),fill='#122c44',width=5)
    t(x+n+20,1436,scale,25,True)
d.rectangle((0,1510,2399,1619),fill='#122c44')
t(60,1540,'CAD ONLY     /     No vehicle, drive, assembly or handling release',32,True,'white')
B.save('SPARK-1-L21-body.png')
B.resize((1080,729)).save('thumbB.png')
