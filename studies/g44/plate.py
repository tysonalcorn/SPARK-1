# SPDX-License-Identifier: MIT
"""Projected engineering plate of the current S44 working model. Loads only original project geometry."""
from crown import *
import tempfile, subprocess, ctypes, numpy as np
from PIL import Image, ImageDraw, ImageFont
nav=0x1c3652
ivory=0xf3ead7
orange=0xf27528
z=archive(content('L22'))
def palette(name,column):
    return {r['id']:int(r[column],16) for r in read(z.read(name+'.csv'))}
pa=palette('palette','rgb') | palette('colors','sRGB')
def color(k):
    if '__' in k:return {'navy':nav,'ivory':ivory,'orange':orange,'graphite':0x151d2c,'alloy':0x8b9bae}[k.split('__')[-1]]
    if k.startswith(('H9_IR_cheek_bar','H9_opticV_bars','H9_opticV_482_LED','H9_IR_power_LED')):return 0xffb43a
    if k in ('H9_IR_lens_front','H9_IR_inner_liner','H9_IR_front_bezel'):return 0x131c2b
    if k=='H9_IR_privacy_disc':return 0xa65522
    if k=='cheek':return ivory
    if k.startswith('cheek_M'):return nav
    if k=='top_handle':return orange
    if 'plug_path' in k:return 0xbd3573
    if k.endswith('_head'):return nav
    if k.endswith('_reserve') or k.endswith('_socket'):return 0x536579
    if k.endswith('_tread'):return 0x202933
    if k.startswith(('H9_GV_opal','H9_IR_front_bezel')):return 0xffae23
    if k.startswith(('H9_Integral_antenna_cap','H9_cheek_rim','cuff_line','cuff_trim','V25_prox_target','D14_accent')):return orange
    if k.startswith(('cowl_M','bezel_','P9_','T9_','H8_','G28_E_case','G28_E_out','G28_S_case','G28_S_out')):return 0x455569
    if k.startswith(('S9_bumper','S9_cap','V25_prox_shell','G28_','N9_','T26_','TR_pan','H9_S04_visor','cuff','body','P6_cup','D14_')):return nav
    if k.startswith(('trim_tray','H9_panel','V25_dist_shell','trim_forearm','S5_upper','C7_blind_panel','R5_panel','cowl_')):return ivory
    if k.startswith(('hi','lo','H9_IR_lens')):return 0x101d2b
    if k=='adapter':return 0xc45c25
    return pa.get(k,0x96a8ab)
def project(scene,e,center,scale,ww,hh):
    h,w=hh*2,ww*2
    e=np.array(e,dtype=float);e/=np.linalg.norm(e)
    a=np.cross((0,0,1),e);a/=np.linalg.norm(a)
    mat=np.array([a,np.cross(a,e),e],dtype='f').T*(scale*2)
    b=np.full((h,w),-1e6,dtype='f')
    px=np.zeros((h,w,3),dtype='uint8')
    for k,q in scene.items():
        if k in ('H9_GL_guard_PC','D24_exclusion'):continue
        verts,idx=q.tessellate(.115,.24)
        if not len(idx):continue
        pos=(np.asarray([u.toTuple()for u in verts])-np.asarray(center))@mat+[w/2,h/2,0]
        triangles=np.ascontiguousarray(pos[np.asarray(idx)],dtype='f')
        lib.fill_mesh(len(idx),w,h,triangles.ctypes.data,color(k),b.ctypes.data,px.ctypes.data)
    px[b<=-9e5]=[242,245,245]
    return Image.fromarray(px).resize((ww,hh),Image.Resampling.LANCZOS)
def plot():
    v=body22()
    finish=module('finish')|module('tray-mask')
    for k in {k.split('__')[0] for k in finish}: del v[k]
    v.update(finish)
    v={k:t for k,t in v.items() if not k.startswith(('G25_','G30_','K29_'))}|reserve()
    q=Image.new('RGB',(2450,1630),'white')
    d=ImageDraw.Draw(q)
    def text(x,y,s,h,bold=False,ink='#1C3652'):
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if bold else '')+'.ttf',h)
        d.text((x,y),s,fill=ink,font=font)
    text(74,26,'SPARK-1',62,True)
    text(435,50,'G44   /   Arm and wheel packaging review',37)
    text(2035,51,'DIGITAL STUDY',32,True,'#ba4b19')
    d.line((74,121,2375,121),width=4,fill='#ed6e25')
    scenes=[]
    for i,(a,gap) in enumerate([([-115,10,-76],42),(joints(631,1016,0,174),22)]):
        print('view',i,flush=True)
        use={k:t for k,t in v.items()if groups.get(k,-1)<0}|pose(v,a,gap)
        use.update({k:move(t,0,pivot(a)[2],a[2]) for k,t in parts().items()})
        use['top_handle']=carrier()
        scenes.append(use)
        q.paste(project(use,(.92,-1,.28)if not i else (.51,-1,.24),(15,-22,640) if not i else (172,-28,647),.875,945 if not i else 1320,1280),(74 if not i else 1055,148))
    text(84,1447,'01    Folded  /  tray retained',36,True)
    text(1064,1447,'02    Extended  /  1,016 mm mock lever height',36,True)
    text(85,1515,'S44 parked body, L22 head and trim and G44 elbow. Four wheel reservations replace the previous running gear.',29)
    text(85,1562,'Plug routes intersect the front caps. Mounts, guards, cable retention and passive restraint remain open.',29,False,'#96401e')
    q.save(out/'G44.png')
    print('plate complete',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory()as folder:
        srcfile=Path(folder)/'raster.cpp'
        srcfile.write_bytes(z.read('raster.cpp'))
        path=str(Path(folder)/'raster.so')
        subprocess.run(['g++','-std=c++17','-O3','-fPIC','-shared',str(srcfile),'-o',path],check=True)
        lib=ctypes.CDLL(path)
        i,p=ctypes.c_int,ctypes.c_void_p
        lib.fill_mesh.argtypes=[i,i,i,p,i,p,p]
        lib.fill_mesh.restype=None
        plot()
