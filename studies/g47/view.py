# SPDX-License-Identifier: MIT
"""Projected engineering plate of the G47 dual-island fixture. Loads only original project geometry."""
from foundation import *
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
    if k=='shield':return nav
    if k.startswith('front') and '_' in k:return 0x97abba
    if k.endswith('_cowl'):return 0x1f3957
    if k.endswith('0pack'):return 0x326e86
    if 'capture' in k or 'crosshead' in k or '0tie' in k:return orange
    if k.startswith('backup'):return 0x4c657a
    if k.startswith(('main','Dwing','Uwing')):return 0x267280
    if k in ('AM','DC24'):return 0x27435b
    if 'lid_M4' in k:return 0x263649
    if k.endswith('_HTH'):return 0x343e49
    if k.endswith('_1290'):return 0xf19b35
    if k in ['L_tray','R_tray']:return 0x346686
    if '_post' in k:return 0xbb5126 if '_M'not in k else 0x8b99aa
    if k.endswith('_HTH'):return 0xf68a26
    if k.endswith('wall') or k.startswith('transverse'):return 0x326d90
    if k.endswith('tab') and k.startswith('Q'):return orange
    if k.startswith('S46_'):return ivory if k!='S46_apron' else nav
    if k.startswith(('Q0','Q1','Q2','Q3')):return nav if 'shell'in k or 'apron'in k else 0x607882
    if k.startswith('G46_'):return 0x233749 if k in ['G46_hi','G46_lo'] else (orange if k.endswith('face')else 0x647481)
    if k.startswith('G44_'):return color(k[4:])
    if k.startswith('W9_'):return orange if k.endswith(('sweep','flash')) else (ivory if k.endswith(('door','crown')) else nav)
    if k.startswith(('R9_',)):return orange if k.endswith('_line')else (nav if k.endswith(('cap','shield'))else ivory)
    if k.endswith('shell')and k.startswith('V25'):return ivory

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
        if k in ('Dfore_cover','Daft_cover','Ufore_cover','Uaft_cover'):
            x,y,zz=np.asarray([u.toTuple() for u in verts])[np.asarray(idx)].mean(axis=1).T
            strips=np.full(len(x),ivory)
            strips[(abs(y)<342.5)]=nav
            strips[(abs(y)>355.025)]=orange
            strips[(abs(y)>355.025)&(zz>261)&(zz<274)&(abs(x-30)<156)]=nav
            for tone in np.unique(strips):
                tri=np.ascontiguousarray(triangles[strips==tone])
                lib.fill_mesh(len(tri),w,h,tri.ctypes.data,int(tone),b.ctypes.data,px.ctypes.data)
            continue
        lib.fill_mesh(len(idx),w,h,triangles.ctypes.data,color(k),b.ctypes.data,px.ctypes.data)
    px[b<=-9e5]=[242,245,245]
    return Image.fromarray(px).resize((ww,hh),Image.Resampling.LANCZOS)
def plot():
    v=read_gauge('start')
    for k in ['Dface','Dcap','Uface','Ucap']:v.pop(k)
    v.update(read_gauge('lower'));v.update(read_gauge('draw_lugs'))
    export('integrated',v)
    v.update(read_gauge('guard'))
    export('parked',v)
    w=read_gauge('exposed')|read_gauge('draw_lugs')
    q=Image.new('RGB',(2340,1490),'white')
    d=ImageDraw.Draw(q)
    def txt(x,y,t,f=27,c='#1c3652'):
        d.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if f>=30 else '')+'.ttf',f),fill=c)
    txt(38,26,'SPARK-1     /     G47     •     Parked assembly',39)
    txt(1330,36,'MECHANICAL REVIEW      /      INERT CAD ONLY',28,'#b04316')
    scene=project(v,[1,-1.51,.30],[12,0,601],.97,1020,1290)
    q.paste(scene,(36,99))
    print('parked view',flush=True)
    q.paste(project(w,[.65,1,.49],[20,0,220],1.17,1202,640),(1090,99))
    q.paste(project(read_gauge('extended'),[1,.59,.63],[-7,643,161],1.14,1202,566),(1090,823))
    txt(1105,748,'01    /    Open saddle • D side and electronics',31)
    txt(39,1406,'Mast tip 1,219 mm    •    Wheel track 472 mm',30)
    txt(1105,1406,'02    /    Workshop receiver • 240 mm extended',30)
    q.save(out/'G47.png')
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
