# SPDX-License-Identifier: MIT
"""Projected engineering plate of the G48 common-width alternative. Loads only original project geometry."""
from core import *
from hull import study
import pickle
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
    if k.startswith('tower_'):return nav
    if k.endswith('_B30'):return 0x35657c
    if 'strap' in k or 'bridge'in k and k.startswith(('U_','D_')):return 0xe88437
    if k.startswith(('D_','U_')):return (0x213546 if ('M4' in k or 'M5' in k) else 0x53677b if 'wing'in k else 0x9bafb7)
    if k.endswith(('backup_M6_22','backup_M6_62','backup_inboard')):return 0xe47d2c
    if k.endswith('backup_plate'):return 0x3b779b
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
        if isinstance(q,tuple):verts,idx=q
        else:
            verts,idx=q.tessellate(.15,.28)
            verts=np.asarray([u.toTuple() for u in verts])
        if not len(idx):continue
        pos=(verts-np.asarray(center))@mat+[w/2,h/2,0]
        triangles=np.ascontiguousarray(pos[np.asarray(idx)],dtype='f')
        if k in ('D_fore_lid','D_aft_lid','U_fore_lid','U_aft_lid'):
            front=280.7 if k[0]=='D' else 340.7
            x,y,zz=verts[np.asarray(idx)].mean(axis=1).T
            strips=np.full(len(x),ivory)
            strips[(abs(y)<front-12.4)]=nav
            strips[(abs(y)>front+.025)]=orange
            strips[(abs(y)>front+.025)&(abs(zz-(296.8 if k[0]=='D'else 268))<5.5)&(abs(x-30)<156)]=nav
            for tone in np.unique(strips):
                tri=np.ascontiguousarray(triangles[strips==tone])
                lib.fill_mesh(len(tri),w,h,tri.ctypes.data,int(tone),b.ctypes.data,px.ctypes.data)
            continue
        lib.fill_mesh(len(idx),w,h,triangles.ctypes.data,color(k),b.ctypes.data,px.ctypes.data)
    px[b<=-9e5]=[242,245,245]
    return Image.fromarray(px).resize((ww,hh),Image.Resampling.LANCZOS)
def plot():
    M={}
    with (out/'preview.cache').open('rb')as f:
        for i in range(1974):
            k,x,y=pickle.load(f)
            M[k]=(x,y)
    assert len(M)==1974
    keep=read_gauge('keeper')
    narrow=read_gauge('installed')
    new=M|narrow|keep
    wide=M|read_gauge('retire')
    page=Image.new('RGB',(2470,1530),'white')
    def txt(x,y,t,f=27,c='#1c3652'):
        d=ImageDraw.Draw(page)
        d.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if f>=30 else '')+'.ttf',f),fill=c)
    txt(37,29,'SPARK-1    /    G48   •   The same cells in a narrower body',39)
    txt(1920,39,'INERT CAD     /     REVIEW',26,'#ae4a17')
    scene=project(new,[1,-1.58,.27],[18,0,600],1.0,966,1312)
    page.paste(scene,(36,111));print('hero')
    for j,s in enumerate([wide,new]):
        page.paste(project(s,[1,0,.025],[0,-12,600],.945,720,1312),(1020+703*j,111))
        print('front',j)
    txt(43,1446,'G48    /    1,219 mm mast height',32)
    txt(1070,1446,'G47    /    714.4 mm',32)
    txt(1760,1446,'G48    /    629.7 mm',32)
    page.save(out/'G48.png')
    page=Image.new('RGB',(2320,1510),'white')
    txt(33,27,'SPARK-1    /    G48   •   Service geometry',39)
    txt(1800,32,'NO BUILD RELEASE',28,'#ae4a17')
    dcar={r['id'] for r in data('hardware_mass')if r['group']=='car' and r['id'][0]=='D'}
    D={k:v for k,v in narrow.items() if k.startswith('D_')and not k.endswith('lid') and 'shell' not in k}
    page.paste(project(D,[.6,1,.47],[31,222,306],1.72,1100,631),(36,111))
    page.paste(project({k:v for k,v in D.items()if k in dcar},[.4,1,.54],[31,220,281],2.07,1100,631),(1170,111))
    txt(38,749,'01   /   Controller shelf and edge-mounted pack',30)
    txt(1176,749,'02   /   Rigid sled with two draw points',30)
    roller={k:v for k,v in new.items() if k.startswith('Lbackup') or k=='Lwall'}
    page.paste(project(roller,[.46,-1,.34],[-13,140,71],1.9,1100,550),(36,841))
    page.paste(project({k:t for k,t in roller.items()if k!='Lwall'},[-.72,-1,.27],[25,174,42],4.75,1100,550),(1170,841))
    txt(38,1415,'03   /   Inboard keeper spans the axle bore',30)
    txt(1175,1415,'04   /   Cheek removed for bolt inspection',30)
    page.save(out/'service.png')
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
