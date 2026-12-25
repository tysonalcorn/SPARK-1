"""Orthographic view plates from the actual tessellated solids. No illumination or safety test."""
from review import *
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
mesh=np.memmap(lab/'triangles.dat','<f4','r').reshape(-1,3,3)
pos=0
Q={};head=set();body={r['id']:r['color']for r in rows(D/'native/body-colors.csv')}
U=np.array([.69465837,.7193398,0]);V=np.array([-.7193398,.69465837,0]);Z=np.array([0,0,1]);O=1040.7*Z
for r in rows(lab/'parts.csv'):
    k=r['part'];n=int(r['count']);t=mesh[pos:pos+n];pos+=n
    # Hide clear glazing plus the four caster sweep and tooling volumes.
    if k=='H9_GL_guard_PC'or k.startswith('G25_')and k.endswith(('_tool','_sweep')):continue
    c=r['color']or body[k]
    if r['source']=='head':head.add(k)
    if k=='C7_blind_panel':
        a=t.mean(1)-O
        front=(np.hypot(a @ V,a[:,2])<25.2)&(a @ U>152)
        rim=front&(a @ U>=171.99)
        Q['rim']=t[rim],'steel';Q['boss']=t[front&~rim],'navy';head.update(['rim','boss']);t=t[~front]
    if k=='H9_GV_opal':c='amber'
    Q[k]=t,c
assert pos==len(mesh)
outer=('R5_panel','S5_upper','S5_lower','R5_lid','H9_panel','C7_','G2_panel','boss','rim','G2_pin','G2_M3','H9_skin_nut','H9_register','S5_','Q12_','R5_insert','R5_button','R5_pickup','E5_fascia','P6_cup','H9_IR_cheek_bar')
qh=[Q[k]for k in sorted(head)]
cut=[Q[k]for k in sorted(head) if not k.startswith(outer)]
def gaze(yaw,tilt,closed=False):
    pivot=np.array([137,0,1054.7]);origin=np.array([0,0,1066.25])
    a,b=np.radians([yaw,tilt]);s,c=np.sin,np.cos
    R=np.array([[c(a),-s(a),0],[s(a),c(a),0],[0,0,1]]) @ np.array([[c(b),0,-s(b)],[0,1,0],[s(b),0,c(b)]])
    h=np.radians(-92)
    door=np.array([[1,0,0],[0,c(h),-s(h)],[0,s(h),c(h)]])
    for key in sorted(head):
        t,col=Q[key]
        if key=='H9_IR_privacy_disc'and closed:t=(t-origin) @ door.T+origin
        if key.startswith(('H9_GV_','H9_IR_')) and key!='H9_IR_lip' and t[:,:,0].max()>=145:
            t=(t-pivot) @ R.T+pivot
        yield t,col
for tag,y,t,closed in [('open-view',0,0,False),('glance',10,10,False),('closed-view',0,0,True)]:
    view(tag,gaze(y,t,closed),(1,0,0),(170,0,1054.7),4.8,780,760)
view('robot',list(Q.values()),(1,-.66,.155),(0,-9,618),.91,910,1260)
view('scale',list(Q.values()),(1,0,0),(0,0,609.6),1.,795,1300)
view('head',qh,(1,.83,.24),(0,0,1028),2.65,1180,1130)
view('inside',cut,(1,.83,.24),(0,0,1028),2.65,1180,1130)
view('drive',[Q[k]for k in sorted(head)if not k.startswith(('G2_panel','S5_lower','H9_panel','R5_panel','E5_fascia','P6_cup','C7_','rim','boss'))and Q[k][0][:,:,2].min()<974],(1,.63,.59),(0,4,912),2.85,1230,776)
def native(tag):
    result={}
    with zipfile.ZipFile(D/'service/T8.zip')as z:
        for k,q in zip(z.read(tag+'.txt').decode().splitlines(),solids(z,tag),strict=True):
            q=q.translate((0,0,-1040.7)).rotate((0,0,0),(0,0,1),-46)
            a,b=q.tessellate(.05,.16)
            c='amber'if 'M2x8'in k or 'bar'in k else 'navy'if k=='C7_cover'else 'orange'if k in ('T8_cross','T8_nut')else 'teal'if k=='T8_gate'else 'slate'if k in ('T8_core','T8_lid')else'alu'
            result[k]=(np.asarray([p.toTuple()for p in a],'f')[np.asarray(b)],c)
    return result
for tag in ('open','caught','park'):
    T=native(tag)
    group=[t for k,t in T.items()if not k.startswith('T8_')or k in ('T8_gate','T8_core','T8_cross','T8_nut')]
    view(tag,group,(1,.32,.19),(182,0,1),12.8,710,820)
view('axis',list(T.values()),(1,0,0),(184,0,1),12.6,820,820)
f=[]
for k,(q,c)in T.items():
    dist=18 if k=='T8_core'else 31 if k=='T8_gate'else 60 if k=='T8_body'or 'M2x10'in k else 78 if k in ('T8_lid','T8_cross','T8_nut')else 103 if 'tie'in k else 0
    f.append((q+np.array([dist,0,0],'f'),c))
view('stack',f,(.46,-1,.27),(228,0,0),10.9,1780,840)
receiver=native('receiver')
tri=receiver.pop('C7_blind_panel')[0];a=tri.mean(1)
mask=(np.hypot(a[:,1],a[:,2])<25.2)&(a[:,0]>152);lip=mask&(a[:,0]>=171.99)
rh=list(receiver.values())+[(tri[~mask],'ivory'),(tri[mask&~lip],'navy'),(tri[lip],'steel')]
view('transfer',rh+list(native('out100').values()),(.60,-1,.25),(224,0,0),8.9,1700,880)
view('web',rh,(1,-.22,.14),(159,0,0),11,920,740)
