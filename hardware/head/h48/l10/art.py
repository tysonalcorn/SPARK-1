"""Orthographic view plates from the actual tessellated solids. No illumination or safety test."""
import mount
from model import *
from review import D
from PIL import Image
from scipy.ndimage import gaussian_filter
import ctypes,subprocess
lab=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]);dest.mkdir(exist_ok=True,parents=True)
subprocess.run(['g++','-shared','-std=c++17','-O3','-fPIC',str(D/'raster.cpp'),'-o',str(lab/'raster.so')],check=True)
lib=ctypes.CDLL(str(lab/'raster.so'))
i=ctypes.c_int;p=ctypes.c_void_p
lib.fill_mesh.argtypes=[i,i,i,p,i,p,p];lib.fill_mesh.restype=None
palette=dict(brass=0xCA9B56,ink=0x122038,navy=0x243B61,slate=0x56728B,alu=0xA5B9CA,teal=0x008878,ivory=0xF5E9D3,amber=0xFFAB2B,black=0x202637,rubber=0x232B39,white=0xF8F8EB,orange=0xFA641C,pcb=0x306B66,red=0xBA4923,blue=0x3085A0,steel=0x90A6B6)
def view(tag,items,eye,center,scale,w,h,aa=2):
    if len(sys.argv)>3 and tag not in sys.argv[3:]:return
    w*=aa;h*=aa;scale*=aa
    v=np.array(eye,float);v/=np.linalg.norm(v)
    r=np.cross([0,0,1],v);r/=np.linalg.norm(r)
    T=np.asarray([r,np.cross(r,v),v],dtype='f').T*scale
    off=np.array([w/2,h/2,0],dtype='f')-np.asarray(center,'f') @ T
    depth=np.full((h,w),-1.e6,'f');pix=np.zeros((h,w,3),'uint8')
    for tri,color in items:
        if not len(tri):continue
        xyz=np.ascontiguousarray(tri @ T+off,'f')
        lib.fill_mesh(len(xyz),w,h,xyz.ctypes.data,palette[color],depth.ctypes.data,pix.ctypes.data)
    visible=depth>-999999
    f=np.zeros_like(depth)
    for s in [4,9,20,42,85]:
        for di,dj in [(0,1),(0,-1),(1,0),(-1,0)]:
            dd=np.roll(depth,(di*s,dj*s),(0,1))-depth
            f+=np.where((dd>s*.40)&(dd<500),np.minimum(dd/(s*3),1),0)*.059
    shade=gaussian_filter(f,3)
    shade+=(visible&((abs(depth-np.roll(depth,1,1))>4)|(abs(depth-np.roll(depth,1,0))>4)))*.19
    out=np.full_like(pix,(241,245,246));out[visible]=np.clip(pix[visible]*(1-shade[visible,None]),0,255)
    y,x=np.where(visible)
    print(tag,x.min()/aa,x.max()/aa,y.min()/aa,y.max()/aa,flush=True)
    Image.fromarray(out).resize((w//aa,h//aa),Image.Resampling.LANCZOS).save(dest/(tag+'.png'))

# Read the registered L8 cache, then substitute all 52 L9 items by occurrence name.
mesh=np.memmap(lab/'triangles.dat','<f4','r').reshape(-1,3,3)
body={r['id']:r['color']for r in rows(D/'native/body-colors.csv')}
records=rows(HERE/'cad/register.csv')
ignore={r['replaces']for r in records}|{'H9_GL_guard_PC'}
pos=0
model={}
for r in rows(lab/'parts.csv'):
    k=r['part'];n=int(r['count']);t=mesh[pos:pos+n];pos+=n
    if k in ignore or k.startswith('G25_')and k.endswith(('_tool','_sweep')):continue
    model[k]=t,'amber' if k=='H9_GV_opal'else r['color']or body[k]
assert pos==len(mesh)
def tri(q):
    p,f=q.tessellate(.03,.10)
    return np.array([x.toTuple()for x in p],dtype='f')[np.array(f)]
def color(k):
    return 'teal' if k.startswith('N9_door_')else 'navy'if k.startswith('N9_fixed_')else 'orange' if k.startswith('N9_M')else 'brass' if k.startswith(('N9_shim','N9_insert')) else 'steel'
with zipfile.ZipFile(HERE/'cad/N9.zip')as z:
    for r,q in zip(records,solids(z,'parts'),strict=True):
        k=r['id']
        model[k]=tri(q),color(k)

for k in mount.DROP:del model[k]
for table,archive in [('neck/register.csv','neck/K10.zip'),('design/change.csv','design/L10.zip')]:
    with zipfile.ZipFile(mount.D/archive)as z:
        for rec,q in zip(rows(mount.D/table),solids(z,'parts'),strict=True):
            if rec['replaces']:del model[rec['replaces']]
            model[rec['id']]=tri(q),rec.get('color','steel')
survey={r['id']for r in rows(mount.D/'design/change.csv')}
assert len(model)==2126,len(model)


def frame(which):
    for k,(t,col)in model.items():
        a,b=t.min(axis=(0,1)),t.max(axis=(0,1))
        if col=='teal' and k.startswith('N9_door'):col='navy'
        if which=='module':
            if k not in survey or k.startswith(('Fit_','Rear','CR','Aft','LaserR')):continue
            if k.startswith(('Cap','Cover')):
                t=t+np.asarray([53.0,0,-9.345],'f')
        if which=='fore'and (b[0]<50 or a[2]>850 or b[2]<399):continue
        if which=='aft'and (a[0]>-40 or a[2]>850 or b[2]<399):continue
        if which=='neck':
            if not k.startswith(('K10_','N9_M','N9_shim','U24_neck','L_base')):continue
            if k.startswith('U24_neck'):pass
            elif k.startswith('K10_'):col='teal'
            else:
                t=t+np.array([0,0,32 if k.startswith(('N9_M','U24_neck'))else 21 if k.startswith('N9_shim')else 14],'f')
                col='orange'if k.startswith('N9_M')else 'alu'
        yield t,col


view('park',frame('all'),(1,-.47,.23),(0,-30,657),1.04,995,1620)
view('fore',frame('fore'),(1,.48,.28),(164,-7,615),2.17,1030,830)
view('aft',frame('aft'),(-1,.48,.30),(-163,0,616),2.17,1030,830)
view('module',frame('module'),(.38,1,.32),(163,0,620),3.17,1120,1090)
view('neck',frame('neck'),(.50,1,1.15),(0,-5,890),2.69,1150,845)
