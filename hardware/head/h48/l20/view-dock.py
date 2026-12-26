from core import *
import subprocess,tempfile,ctypes,numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
with zipfile.ZipFile("dock.zip")as z:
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
    if k=='adapter_disc':return 0xe7a549
    if k=='tool_063_A':return 0x15777f
    if k=='master_063_K':return 0x2b4962
    if k=='support_boundary':return 0x9aaeb5
    if 'axis_' in k or 'dowel' in k:return 0x2c424e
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
t(60,36,'SPARK-1     /     L20     •     ISOLATED HEAD REVIEW',26,True,'#177078')
t(60,84,'A detachable interface for the unpowered eye and head',51,True)
t(60,180,'01    Shell and iris on a fixed flange',32,True)
t(1250,180,'02    Underside of the adapter disc',32,True)
B.paste(draw(D,[1,-.45,.15],[0,0,1063],2.90,1130,1200),(60,245))
E={k:q for k,q in D.items()if k=='adapter_disc'or k.startswith('mount_')}
B.paste(draw(E,[.65,-.55,-.7],[0,0,972],7.9,1080,733),(1250,245))
t(1250,1010,'Ø111 mm disc with a centering pilot',30,True,'#98601f')
t(1250,1065,'Four lower mounting axes on a 63 mm circle.',28)
t(1250,1115,'Six upper M4 screws retain the crown.',28)
t(1250,1192,'The two blocks represent the SCHUNK CMS 063 pair.',26)
t(1250,1235,'The lever, internals and external foundation are omitted.',26)
t(1250,1278,'The clear eye shield is hidden for visibility.',26)
t(1250,1346,'Industrial workshop concept only. No handling release.',26,True,'#9a4522')
for x,n,scale in [(90,290,'100 mm'),(1260,395,'50 mm')]:
    d.line((x,1457,x+n,1457),fill='#122c44',width=5)
    t(x+n+20,1436,scale,25,True)
d.rectangle((0,1510,2399,1619),fill='#122c44')
t(60,1540,'CAD ONLY     /     The isolated assembly carries no drive, slip ring or tower load',32,True,'white')
B.save('SPARK-1-L20-dock.png')
B.resize((1080,729)).save('thumbD.png')
