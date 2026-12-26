"""Render original S43 geometries. Original raster.cpp from SPARK-1 L8."""
from vehicle import *
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import subprocess,ctypes,math
if not Path('raster.cpp').exists():raise ValueError('raster.cpp required')
with tempfile.TemporaryDirectory()as t:
    so=str(Path(t)/'render.so')
    subprocess.check_call(['g++','-std=c++17','-O3','-fPIC','-shared','raster.cpp','-o',so])
    lib=ctypes.CDLL(so)
I,P=ctypes.c_int,ctypes.c_void_p
lib.fill_mesh.argtypes=[I,I,I,P,I,P,P]
lib.fill_mesh.restype=None
col={r['id']:int(r['rgb'],16)for r in read('palette.csv')}
def name(k):return k.split('-',1)[1]if '-'in k else k
def tone(k):
    s=name(k)
    if k.startswith('S43-'):return 0x079994
    if 'opal'in k:return 0xffb036
    if s in col:return col[s]
    if s.startswith(('V25_','R5_panel','R5_lid','C7_cover','W9_shell','E5_fascia')):return 0xEEE4CE
    if s.startswith(('N9_','H9_','R9_','G28_','T9_','P6_')):return 0x284669
    if s.startswith(('QTR_A','C30_')):return 0xd96c24
    if s.startswith(('CRBF','stator')):return 0x147c88
    if 'M5' in s or 'M4'in s or 'M3' in s:return 0x506477
    return 0x90a5b4
@lru_cache(None)
def mesh(q):
    verts,idx=q.tessellate(.075,.22)
    return np.array([u.toTuple()for u in verts]),np.array(idx)
def draw(items,v,c,scale,w,h,color=tone):
    scale*=2;w*=2;h*=2
    e=np.asarray(v,float);e/=np.linalg.norm(e)
    a=np.cross((0,0,1),e);a/=np.linalg.norm(a)
    mat=np.array([a,np.cross(a,e),e],dtype='f').T*scale
    b=np.full((h,w),-1e6,dtype='f');px=np.zeros((h,w,3),dtype='uint8')
    for k,q in items.items():
        if k.endswith('H9_GL_guard_PC'):continue
        verts,idx=mesh(q)
        if not len(idx):continue
        pos=(verts-np.asarray(c))@mat+[w/2,h/2,0]
        triangles=np.ascontiguousarray(pos[idx],dtype='f')
        lib.fill_mesh(len(idx),w,h,triangles.ctypes.data,color(k),b.ctypes.data,px.ctypes.data)
    bg=(241,245,245)
    mask=b>-9e5
    px[~mask]=bg
    for delta,axis in [(2,0),(-2,0),(2,1),(-2,1)]:
        other=np.roll(b,delta,axis)
        bound=(other-b>18*scale)&mask
        px[bound]=(px[bound]*.86).astype('uint8')
    return Image.fromarray(px).resize((w//2,h//2),Image.Resampling.LANCZOS)
def text(d,x,y,label,size=26,bold=False,fill='#123149',anchor='la'):
    d.text((x,y),label,font=ImageFont.truetype('DejaVuSans'+('-Bold'if bold else '')+'.ttf',size),fill=fill,anchor=anchor)
if __name__=='__main__':
    D0=readorder(D/'paired-body.zip')
    m={r['id']:r['group']for r in read(D/'paired-index.csv')}
    def skin(k):return m[k]=='08-shell' or name(k).startswith(('R9_','V25_','H9_panel','H9_skin','H9_lid','H9_cheek','N9_fixed','N9_door','R5_','C7_cover','E5_fascia','S5_','H12_'))
    save('view',[dict(id=k,rgb=f'{tone(k):06X}',hidden_open=int(skin(k)),shield=int(k.endswith('H9_GL_guard_PC')),release=0)for k in D0])
    B=Image.new("RGB",(2304,2060),"#f1f5f5");d=ImageDraw.Draw(B)
    text(d,62,34,'SPARK-1     /     S43     •     DIGITAL FIT REVIEW',26,True,'#006e70')
    text(d,62,89,'One parked assembly, two views',55,True)
    text(d,62,166,'S30 body with L20 upper and four new rails     /     1,977 model records     /     No load or motion release',31)
    for i,label in enumerate(['01     Exterior','02     Covers hidden']):
        p={k:q for k,q in D0.items()if i==0 or not skin(k)}
        x=1152*i
        im=draw(p,[1,-.68,.26],[12,-14,609],1.157,1152,1570)
        B.paste(im,(x,272))
        im.save(D/('open.png'if i else 'exterior.png'))
        text(d,x+65,237,label,30,True)
        print(label,len(p),flush=True)
    d.line((1152,225,1152,1810),fill='#b3c6cc',width=2)
    d.line((66,1862,2240,1862),fill='#b3c6cc',width=2)
    text(d,65,1881,'1,219.2 mm to the mast tip  /  48.0 in',34,True)
    text(d,65,1940,'Shared orthographic scale. Teal rails connect the neck to the posts. Black drums show caster travel.',26)
    text(d,65,1982,'Wheel and power hardware remain the parked reference. Supports, drive, wiring and independent restraint are unresolved.',24,False,'#8f3f18')
    for j in range(5):d.rectangle((1886+58*j,1902,1886+58*(j+1),1926),fill=('#123149'if j%2==0 else '#cfdbde'))
    text(d,1886,1869,'250 mm in image plane',22,True)
    B.save(D/'paired.png')
    focus={k:v for k,v in D0.items()if k.startswith(('S43-','L20-stay'))or '-U24_neck' in k or (m[k]=='01-frame'and bb(v)[5]>840 and bb(v)[2]<865)}
    img=draw(focus,[1,-.55,.7],[0,0,875],3.18,1320,900)
    img.save(D/'mount.png')
    B.thumbnail((900,805));B.save('../../../work/thumb.png')

