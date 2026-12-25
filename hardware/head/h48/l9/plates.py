"""Orthographic view plates from the actual tessellated solids. No illumination or safety test."""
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
def stage(dx,limit=False):
    for k,(t,col)in model.items():
        moves=k.startswith(('N9_door_1_1','N9_cap_1_1','N9_rivet_1_1'))
        if limit and not k.startswith('N9_') and (t[:,:,2].max()<864 or t[:,:,2].min()>975):continue
        if dx>0 and moves:
            t=t+np.array([dx+(10 if k.startswith('N9_cap_')else 0),0,0],'f')
        yield t,('navy'if col=='teal'and dx==0 and k.startswith('N9_door_')else col)
view('park',stage(0),(.65,1,.18),(0,0,998),2.45,1010,1230)
view('door',stage(151,True),(.33,1,.40),(32,0,918),2.8,1510,790)
view('seat',stage(244,True),(.19,1,.58),(53,136,920),7.5,1200,780)
with zipfile.ZipFile(HERE/'cad/coupons.zip')as z:
    coupons=dict(zip(z.read('parts.txt').decode().splitlines(),solids(z,'parts'),strict=True))
pair=[];door=[]
for k,q in coupons.items():
    if k.startswith(('N9_M','U24','L_base','N9_shim')):
        delta=14 if k.startswith('N9_M')else 9 if k.startswith('N9_shim')else 5 if k=='L_base'else 0
        pair.append((tri(q.translate((0,0,delta))),color(k)if k.startswith('N9_')else 'slate'if delta else 'alu'))
    else:
        delta=30 if k.startswith('N9_rivet')else 20 if k.startswith('N9_door')else 26 if k.startswith('N9_cap')else 3 if k.startswith('N9_insert')else 0
        # Cut through the axial tunnel to expose receiver, retainer and screw.
        if k.startswith(('N9_door','N9_fixed')):
            q=q.cut(box(0,90,110,140,905,918))
        door.append((tri(q.translate((delta,0,0))),color(k)))
view('pair',pair,(.58,1,.47),(61,138,881),17,910,880)
view('latch',door,(.22,-1,.68),(57,142,906),12.8,1380,680)
