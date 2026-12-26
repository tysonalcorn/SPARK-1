from core import *
import subprocess,tempfile,ctypes,numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
with zipfile.ZipFile("table.zip")as z:
    D=dict(zip(z.read("order.txt").decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read("assembly.brep"))).Solids(),strict=True))
f=Path(sys.argv[1])
assert sha(f.read_bytes())=='12327524ec037fc677982cfba73683a7c397f681a01a1be13060a689c7365962'
with zipfile.ZipFile(f) as z:
    s=z.read('hardware/head/h48/l8/raster.cpp')
    c=z.read('hardware/head/h48/l8/native/members.csv')
assert sha(s)=='08fea6761b7ce3eca18eab8e9ad87429a3dc1acd4761caa51331d4ea8e06b0d3'
assert sha(c)=='3a923fea8ecddd1330ba9cb412662e037023d0f28b1d74ad182367a768a85bcc'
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
    if k=='QTR_A_160_25N':return 0xee8c34
    if k=='CRBF5515ATUU':return 0x157b82
    if k=='site_boundary':return 0xbac4c9
    if k in roles:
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
t(60,36,'SPARK-1     /     L20     •     UNPOWERED REVIEW',26,True,'#177078')
t(60,84,'Direct-drive neck on a separate bench fixture',53,True)
t(60,180,'01    Retained crown, camera and iris',32,True)
t(1250,180,'02    Section through the axis',32,True)
B.paste(draw(D,[1,-.45,.21],[0,0,996],2.40,1130,1200),(60,245))
E={}
for k,q in D.items():
    if k not in roles or roles[k].startswith(('bench','collar')) or k=='crown':continue
    if bb(q)[0]>-.01:continue
    p=q.intersect(box(-115,0,-115,115,835,991))
    if p.Solids():E[k]=p
B.paste(draw(E,[1,-.07,.14],[0,0,918],4.4,1080,664),(1250,245))
t(1250,947,'A    Ø120 × 15 mm crossed roller bearing',31,True,'#15646d')
t(1250,992,'The bearing takes the radial and overturning loads.',27)
t(1250,1054,'B    Ø160 × 25.5 mm motor reserve',31,True,'#a64f0e')
t(1250,1101,'The rotor and stator share one orange space claim.',27)
t(1250,1164,'C    Ø42 mm central cable passage',31,True,'#355980')
t(1250,1212,'The rotary unit needs a separate mount and side exit.',27)
t(1250,1288,'The two purchased components are dimensional proxies.',25)
t(1250,1327,'The clear eye shield is hidden in the left view.',25)
for x,n in [(90,240),(1260,440)]:
    d.line((x,1457,x+n,1457),fill='#122c44',width=5)
    t(x+n+20,1436,'100 mm',25,True)
d.rectangle((0,1510,2399,1619),fill='#122c44')
t(60,1540,'CAD ONLY     /     Foundation, guarding, retention and live operation remain unqualified',31,True,'white')
B.save('SPARK-1-L20.png')
B.resize((1080,729)).save('thumb.png')
