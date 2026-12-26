from core import *
import subprocess,tempfile,ctypes,numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
D=unpack("bench")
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
roles={r['id']:r['group']for r in csv.DictReader(open('L21-mass.csv'))}
palette={r['id']:int(r['rgb'],16)for r in csv.DictReader(open('palette.csv'))}
def tint(k):
    if k in ['Y_plate','T_plate','T_cap','housing','fork','outer_clamp']:return 0x4e7791
    if k in ['grid']:return 0x475c6a
    if k.startswith(('bench_cable','motor','plug')):return 0x1fa47c
    if k in ['rotor','inner_clamp','rotary_driver']:return 0xe8b960
    if k.startswith(('saddle','cable_')):return 0x1e4451
    if k=='TBM2G09413A':return 0xf08030
    if k=='CRBS808VUU':return 0x008896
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

def read(s):return dict(zip(Path(s+'.txt').read_text().splitlines(),cq.Shape.importBrep(s+'.brep').Solids(),strict=True))
def bar(x,y,s,l='100 mm'):
    d.line((x,y,x+s,y),fill='#122c44',width=5)
    t(x+s+20,y-19,l,24,True)
t(60,36,'SPARK-1      /      L22      •      TABLETOP HEAD',26,True,'#177078')
t(60,84,'A fixed bench mount for the camera and expressive eye',49,True)
t(60,180,'01    Complete parked head',32,True)
t(1250,180,'02    Lead exit below the collar',32,True)
W=read('exit')
B.paste(draw(D|W,[1,-.55,.27],[29,0,1031],2.28,1130,1165),(60,245))
E={k:q for k,q in D.items()if k not in roles or k.startswith('stay')}
B.paste(draw(E|W,[.32,-1,.45],[65,0,913],2.39,1080,700),(1250,245))
t(1250,975,'03    Gaze study    /    straight and 10° left, 10° up',28,True)
Z={k:q for k,q in D.items() if k.startswith(('H9_GV_','H9_IR_','H9_GL_')) and 'cheek' not in k}
p=(137,0,1054.7)
for i in [0,1]:
    def turn(k,q):
        if not i or k.startswith(('H9_GL_','H9_IR_lip','H9_GV_AZ_')):return q
        if not k.startswith(('H9_GV_EL_','H9_GV_elevation_frame')):q=q.rotate(p,(137,1,1054.7),-10)
        return q.rotate(p,(137,0,1055.7),10)
    B.paste(draw({k:turn(k,q) for k,q in Z.items()},[1,0,0],[137,0,1054.7],3.24,530,392),(1250+i*550,1035))
bar(90,1457,228)
t(1250,1440,'Glance is kinematic. Linkages and optics need tests.',25)
d.rectangle((0,1510,2399,1619),fill='#122c44')
t(60,1540,'CAD ONLY     /     Clear visor hidden in views. The M6 grid needs an independently verified foundation.',29,True,'white')
B.save('SPARK-1-L22.png')
B.resize((1080,729)).save('thumb.png')
print('bench done')
D=unpack('vehicle')
W=read('rotary')
B=Image.new('RGB',(2400,1620),'white');d=ImageDraw.Draw(B)
t(60,36,'SPARK-1      /      L22      •      CHASSIS COMPARISON',26,True,'#177078')
t(60,84,'Separate the neck drive from the upright frame',51,True)
t(60,180,'01    Reference S43 body    /    1,219 mm',32,True)
t(1150,180,'02    Direct seat and axial rotary feed',32,True)
B.paste(draw(D|W,[1,-.52,.17],[0,0,610],.9,1020,1200),(60,245))
E={}
for r in csv.DictReader(open('mass.csv')):
    if not r['scope'].startswith('vehicle'):continue
    k=r['id'];q=D[k]
    if bb(q)[0]>-.01:continue
    a=q.intersect(box(-120,0,-140,140,700,991))
    if a.Solids():E[k]=a
B.paste(draw(E|W,[1,-.23,.17],[0,0,858],3.12,1180,886),(1150,245))
t(1150,1150,'Teal    Ø96 IKO race      /      Orange    Ø94 motor',28,True,'#15646d')
t(1150,1196,'Violet    Ethernet slip ring      /      Green    Route gauges',28,True,'#78396a')
t(1150,1258,'Half section hides the collar, body and crown.',26)
t(1150,1301,'Drive, race and slip ring are dimensional reserves.',26)
t(1150,1345,'The body at left retains its original battery and chassis.',26)
bar(90,1457,180,'200 mm');bar(1170,1457,312)
d.rectangle((0,1510,2399,1619),fill='#122c44')
t(60,1540,'CAD ONLY     /     No powered yaw. Thermal limits, rotor retention, cable fit and the battery bay remain open.',28,True,'white')
B.save('SPARK-1-L22-neck.png')
B.resize((1080,729)).save('thumbN.png')
