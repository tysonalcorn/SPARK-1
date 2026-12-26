# SPDX-License-Identifier: MIT
"""Projected engineering plate of the current S44 working model. Loads only original project geometry."""
from pod import *
import tempfile, subprocess, ctypes, numpy as np
from PIL import Image, ImageDraw, ImageFont
nav=0x1c3652
ivory=0xf3ead7
orange=0xf27528
z=package("L22")
def palette(name,column):
    return {r['id']:int(r[column],16) for r in read(z.read(name+'.csv'))}
pa=palette('palette','rgb') | palette('colors','sRGB')
def color(k):
    if k.startswith('S45_'):return ivory if k=='S45_keel' else (0x7f8c9a if 'insert' in k else nav)
    if k.startswith(('Lfore','Rfore','Raft','Laft','L_rail','R_rail')):
        return 0x18222a if k.endswith(('_plug','_tread')) else (0xc25422 if k.endswith(('_plate','_rail'))else 0x556c7e)
    if '__' in k:return {'navy':nav,'ivory':ivory,'orange':orange,'graphite':0x151d2c,'alloy':0x8b9bae}[k.split('__')[-1]]
    if k.startswith(('H9_IR_cheek_bar','H9_opticV_bars','H9_opticV_482_LED','H9_IR_power_LED')):return 0xffb43a
    if k in ('H9_IR_lens_front','H9_IR_inner_liner','H9_IR_front_bezel'):return 0x131c2b
    if k=='H9_IR_privacy_disc':return 0xa65522
    if k=='cheek':return ivory
    if k.startswith('cheek_M'):return nav
    if k in ('T','top_handle','ordinary'):return orange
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
        verts,idx=q.tessellate(.15,.28)
        if not len(idx):continue
        pos=(np.asarray([u.toTuple()for u in verts])-np.asarray(center))@mat+[w/2,h/2,0]
        triangles=np.ascontiguousarray(pos[np.asarray(idx)],dtype='f')
        lib.fill_mesh(len(idx),w,h,triangles.ctypes.data,color(k),b.ctypes.data,px.ctypes.data)
    px[b<=-9e5]=[242,245,245]
    return Image.fromarray(px).resize((ww,hh),Image.Resampling.LANCZOS)
def plot():
    v=read_gauge('overview')
    upgrade({k:t for k,t in v.items()if k.startswith(('bezel_arm_','bezel_bar','trim_forearm'))})
    def module(stem):return models(z.read(stem+'.zip'))
    finish=module('finish')|module('tray-mask')
    for k in {k.split('__')[0] for k in finish}:
        if k in panels():print('skip stale finish',k);continue
        del v[k]
    finish={k:t for k,t in finish.items()if k.split('__')[0] not in panels()}
    v.update(finish)
    v.update(read_gauge('pod'))
    q=Image.new('RGB',(2450,1630),'white')
    d=ImageDraw.Draw(q)
    def text(x,y,s,h,bold=False,ink='#1C3652'):
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if bold else '')+'.ttf',h)
        d.text((x,y),s,fill=ink,font=font)
    text(74,26,'SPARK-1',62,True)
    text(435,50,'G45    /    Side-folding arm and service covers',37)
    text(2035,51,'DIGITAL STUDY',32,True,'#ba4b19')
    d.line((74,121,2375,121),width=4,fill='#ed6e25')
    scenes=[]
    for i,(a,gap) in enumerate([([-115,10,-76],42),(joints(631,1016,0,174),22)]):
        print('view',i,flush=True)
        use=place(v,a,gap)
        q.paste(project(use,(.92,-1,.28)if not i else (.51,-1,.24),(15,-22,640) if not i else (172,-28,647),.875,945 if not i else 1320,1280),(74 if not i else 1055,148))
    text(84,1447,'01    Folded  /  tray retained',36,True)
    text(1064,1447,'02    Extended  /  1,016 mm mock lever height',36,True)
    text(85,1515,'S45 panels, tray lip and cable cover, L22 head, G44 elbow and G45 wheel stations. Mast tip 1,219 mm.',29)
    text(85,1562,'Arm poses only. Transparent guard omitted for visibility. Drive, grip and fall restraint remain unqualified.',29,False,'#96401e')
    q.save(out/'G45.png')
    sc=read_gauge('pod')
    sc['C30_crossmember']=v['C30_crossmember']
    q=Image.new('RGB',(2060,1160),'white')
    d=ImageDraw.Draw(q)
    text(55,35,'G45    /    Independent wheel stations',40,True)
    text(1630,44,'FIT STUDY ONLY',30,True,'#ba4b19')
    d.line((55,105,2000,105),width=4,fill='#ed6e25')
    q.paste(project(sc,(1,-.51,.86),(-10,0,95),1.33,990,799),(36,112))
    cut={k:t for k,t in sc.items()if k.startswith(('Lfore','L_rail','K29_bolt_L','K29_low_L'))}
    q.paste(project(cut,(-.48,-1,.75),(120,127,102),2.78,916,799),(1091,112))
    text(55,937,'01   /   Four contact patches',33,True)
    text(1091,937,'02   /   Forward plate, inside face',33,True)
    text(55,1005,'Orange indicates custom aluminum. The existing center bridge carries both side rails.',28)
    text(55,1052,'Motor shapes and M16 leads are reservations. Four face holes per station await supplier confirmation.',28,False,'#96401e')
    q.save(out/'foundation.png')
    q=Image.new('RGB',(2060,1110),'white')
    d=ImageDraw.Draw(q)
    text(55,35,'G45    /    Replaceable finger geometry',40,True)
    text(1630,44,'FIT STUDY ONLY',30,True,'#ba4b19')
    d.line((55,105,2000,105),width=4,fill='#ed6e25')
    a=read_gauge('tray_pair')
    b=read_gauge('holder_pair')
    au={k:t for k,t in a.items()if k in ('ordinary','lo','hi','body')}
    bu={k:t for k,t in b.items()if k in ('T','S25_sleeve','S25_dummy','hi','lo','body')}
    q.paste(project(au,(.8,-1.,-.40),(265,-263,525),5.0,940,719),(36,142))
    q.paste(project(bu,(.63,-1.,-.32),(138,-263,520),6.3,940,719),(1080,142))
    text(55,885,'01   /   Cylindrical sample',33,True)
    text(1091,885,'02   /   Cable handle',33,True)
    text(55,957,'Curved faces span 38 mm on the sample. Lateral ears bound the travel of the cable handle.',28)
    text(55,1003,'Cropped views of the closed jaws. Contact pressure, secure attachment and release still need testing.',28,False,'#96401e')
    q.save(out/'contact.png')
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
