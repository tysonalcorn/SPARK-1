from core import *
import subprocess,tempfile,ctypes,numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
with zipfile.ZipFile("G41-trial.zip")as z:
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
roles={r['id']:r['role']for r in csv.DictReader(open('G41-installed.csv'))}
def tint(k):
    if k.startswith(('upper-','upper1','leg-','leg1','under-','under1','jaw-','jaw1')):return 0xbc8947
    if k in roles:
        if 'M4' in k or 'M5' in k:return 0x30495d
        if roles[k]=='saddle':return 0xe58b28 if 'AMF' in k else 0xeac07d
        return dict(primary=0x22858b,bracket=0xc47c32,jack=0xeb8a27,shoe=0xeac07d)[roles[k]]
    if 'opal' in k:return 0xffbd40
    if k in color:return color[k]
    if 'panel' in k:return 0xd9d7ce
    if k.startswith('N9_'):return 0x213c56
    return 0x97a9b9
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
t(60,38,'SPARK-1    /    L19     •     STRUCTURAL REVIEW',27,True,'#147779')
t(60,80,'A bolted head and a removable cradle adapter',52,True)
t(60,168,'01    S41 tower and G41 cradle',32,True)
t(1030,168,'02    Fitting the saddles over G41',32,True)
B.paste(draw(D,[1,-.52,.17],[0,0,758],1.00,920,1250),(60,226))
E={k:q for k,q in D.items() if k in roles}
for k in list(D)[:443]:
    if bb(D[k])[5]>798:
        q=D[k].intersect(box(-270,270,-200,200,787,901))
        if q.Solids():E[k]=q
B.paste(draw(E,[.52,-1,.47],[0,0,872],2.11,1310,864),(1030,226))
t(1030,1110,'A    Torso support',31,True,'#147779')
t(1030,1156,'Four bolted stays and two clamped seats on S41.',29)
t(1030,1220,'B    Saddles and jack envelopes',31,True,'#a65815')
t(1030,1265,'The two lower plates sit between the G41 crossbars.',29)
t(1030,1310,'A 4.5 mm side shift fouls a rib. Shared support still needs qualification.',28)
t(1030,1380,'Crown and collar hidden at right. Clear eye shield hidden at left.',25,False,'#415775')
d.line((100,1420,200,1420),fill='#122c44',width=5);t(220,1402,'100 mm',24,True)
d.line((1030,1443,1241,1443),fill='#122c44',width=5);t(1288,1425,'100 mm',24,True)
d.rectangle((0,1510,2399,1619),fill='#122c44')
t(60,1540,'CAD ONLY     /     No lifting, assembly, motion or powered release',32,True,'white')
B.save('SPARK-1-L19-G41.png')
B.resize((1080,729)).save('thumbG.png')
