"""Orthographic view plates from the actual tessellated solids. No illumination or safety test."""
from check import *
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

def tri(q):
    p,f=q.tessellate(.03,.10)
    return np.array([x.toTuple()for x in p],dtype='f')[np.array(f)]
def color(k):
    return 'teal' if k.startswith('N9_door_')else 'navy'if k.startswith('N9_fixed_')else 'orange' if k.startswith('N9_M')else 'brass' if k.startswith(('N9_shim','N9_insert')) else 'steel'


p,b,g,new,t=loadall(Path(sys.argv[2]))
with zipfile.ZipFile(DOUT/'seats.zip')as z:
    updated=dict(zip(z.read('parts.txt').decode().splitlines(),solids(z,'parts'),strict=True))
p.update(updated)
cols={r['id']:r['color']for r in rows(D/'native/members.csv')}
def scheme(k):
    if k=='H9_GV_opal':return 'amber'
    if k.startswith('U13_skin'):return 'navy'
    if k=='U13_iCL57':return 'black'
    if k.startswith('U13_HRP'):return 'teal'
    if k.startswith(('U13_park','U13_tube')):return 'orange'
    if k.startswith(('U13_pad','U13_turn','J2_EM022_','U13_saddle')):return 'brass'
    if k.startswith(('U13_platform','U13_bridge')):return 'alu'
    if k.startswith(('rib-2','U13_')):return 'steel'
    return cols.get(k,'steel')
hide=('R5_','S5_','C7_','H9_register_','H9_opticV_','H9_cheek_','H9_IR_cheek_','H9_panel_','H9_lid_rim','H9_S04_visor','H9_skin_nut_','H9_return_','H9_O12_hood','S5_lower','S5_upper','R5_lid','R5_panel','C7_blind','E5_fascia','U13_skin','U13_cover_','H12_M3_')
wanted={k for k in g if k!='H9_GL_guard_PC'}|{'rib-20','rib-21'}
mesh={}
# Read the unchanged L8 cache only when present. Rebuild all new bodies.
if (lab/'triangles.dat').exists():
    pool=np.memmap(lab/'triangles.dat','<f4','r').reshape(-1,3,3)
    idx=0
    for r in rows(lab/'parts.csv'):
        n=int(r['count'])
        k=r['part']
        if k in wanted and k in cols and k not in new and k not in updated:
            mesh[k]=pool[idx:idx+n],scheme(k)
        idx+=n
    assert idx==len(pool)
for k in sorted(wanted-set(mesh)):mesh[k]=tri(p[k]),scheme(k)
def select(seq):return [mesh[k]for k in sorted(seq)]
print('rendered head records',len(mesh))
view('on',select(wanted),(1,-.53,.22),(0,0,980),2.23,1080,1210)
view('off',select(k for k in wanted if not k.startswith(hide)),(1,-.70,.29),(0,0,980),2.23,1080,1210)
view('yaw',select(k for k in wanted if k in new and not k.startswith(('U13_skin','U13_cover','U13_tube','U13_park','U13_platform','U13_output')) or k.startswith(('rib-2','J2_EM022'))),(.66,-1,.60),(0,-9,839),3.28,980,928)
view('lock',select(k for k in wanted if g.get(k)not in ('upper',) and not k.startswith(('U13_skin','U13_cover'))),(-.89,-1,.52),(0,0,877),3.0,996,877)
