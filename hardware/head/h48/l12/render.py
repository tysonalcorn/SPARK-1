"""Orthographic view plates from the actual tessellated solids. No illumination or safety test."""
from stay import *
D=HERE.parent/'l8'
from PIL import Image
from scipy.ndimage import gaussian_filter
import ctypes,subprocess
lab=Path(sys.argv[1]).resolve()
dest=lab;dest.mkdir(exist_ok=True,parents=True)
subprocess.run(['g++','-shared','-std=c++17','-O3','-fPIC',str(D/'raster.cpp'),'-o',str(lab/'raster.so')],check=True)
lib=ctypes.CDLL(str(lab/'raster.so'))
i=ctypes.c_int;p=ctypes.c_void_p
lib.fill_mesh.argtypes=[i,i,i,p,i,p,p];lib.fill_mesh.restype=None
palette=dict(brass=0xCA9B56,ink=0x122038,navy=0x243B61,slate=0x56728B,alu=0xA5B9CA,teal=0x008878,ivory=0xF5E9D3,amber=0xFFAB2B,black=0x202637,rubber=0x232B39,white=0xF8F8EB,orange=0xFA641C,pcb=0x306B66,red=0xBA4923,blue=0x3085A0,steel=0x90A6B6)
def view(tag,items,eye,center,scale,w,h,aa=2):
    if len(sys.argv)>2 and tag not in sys.argv[2:]:return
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

def tri(q):
    p,f=q.tessellate(.03,.10)
    return np.array([x.toTuple()for x in p],dtype='f')[np.array(f)]
def color(k):
    return 'teal' if k.startswith('N9_door_')else 'navy'if k.startswith('N9_fixed_')else 'orange' if k.startswith('N9_M')else 'brass' if k.startswith(('N9_shim','N9_insert')) else 'steel'

old,mass=load_head()
p,h=parked(old)
cols={r['id']:r['color']for r in rows(D/'native/members.csv')}
def scheme(k):
    if k=='H9_GV_opal':return 'amber'
    if k.startswith('H12_bar'):return 'teal'
    if k.startswith('H12_'):return 'orange'
    if k.startswith('K10'):return 'slate'
    return cols.get(k,color(k))
show=['L_crown_plate','L_base','L_rotor','L_cup','L_HTD_420','L_120T_blank','L_spindle']
if len(sys.argv)==2 or 'head' in sys.argv:
    parts={k:(tri(q),scheme(k))for k,q in p.items()if k!='H9_GL_guard_PC'}
    view('head',parts.values(),(1,-.53,.27),(0,0,1044),2.45,1210,1050)
else:parts={k:(tri(p[k]),scheme(k))for k in show+list(h)}
view('struts',[parts[k]for k in show+list(h)],(1,-.46,.47),(-8,0,928),2.87,1190,835)
with zipfile.ZipFile(OUT/'mounts.zip') as z:
    parts=check_native(rows(OUT/'register.csv'),solids(z,'parts'),'bounds')
def ink(name):
    return 'orange'if name.endswith('_tof')else 'pcb'if name.endswith('_pcb')else 'steel'if ('fix'in name or 'rail'in name)else 'navy'
group=[(tri(q),ink(k))for k,q in parts.items()if k.startswith(('J11_FL','J11_FR'))]
view('edge',group,(1,.18,-.52),(268,0,156),2.16,1250,430)
group=[(tri(q),ink(k))for k,q in parts.items()if k.startswith('J11_N')or k.startswith('J11_shelf')and k!='J11_shelf']
view('nose',group,(1,-.38,-.34),(179,0,481),12.7,970,590)
