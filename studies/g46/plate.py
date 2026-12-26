# SPDX-License-Identifier: MIT
"""Projected engineering plate of the current S46 shoulder fit and open power saddle studies. Loads only original project geometry."""
from core import *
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
        lib.fill_mesh(len(idx),w,h,triangles.ctypes.data,color(k),b.ctypes.data,px.ctypes.data)
    px[b<=-9e5]=[242,245,245]
    return Image.fromarray(px).resize((ww,hh),Image.Resampling.LANCZOS)
def plot():
    s=read_gauge('side_pack')
    w=read_gauge('gear')
    t={k:b for k,b in s.items()if not k.endswith('space') and not k.startswith('T8_')}
    left={k:b for k,b in (w|t).items() if 'cover' not in k}
    cut={k:b for k,b in (w|t).items() if 'cover'not in k or k.startswith('L_')}
    plate=Image.new('RGB',(2200,970),'white')
    for i,b in enumerate([left,cut]):
        plate.paste(project(b,[.56,(-1 if i==0 else 1),.5],[-12,0,156],1.41,1060,730),(27+i*1086,122))
    draw=ImageDraw.Draw(plate)
    for x,y,t in [(37,33,'G46   /   Outboard saddles'),(1120,33,'Candidate split upper cover'),(37,889,'Metal path to both rails. Cable and top capture open.'),(1120,889,'Width 542 mm. Lower trim and chassis excluded.')]:
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32)
        draw.text((x,y),t,fill='#18324E',font=font)
    plate.save(out/'saddles.png')
    v=read_gauge('option')
    q=Image.new('RGB',(2340,1490),'white')
    d=ImageDraw.Draw(q)
    def text(x,y,s,h,bold=False,ink='#1C3652'):
        f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if bold else '')+'.ttf',h)
        d.text((x,y),s,fill=ink,font=f)
    def panel(x,y,items,eye,aim,scale,width,height):
        q.paste(project(items,eye,aim,scale,width,height),(x,y))
    text(42,27,'SPARK-1    /    G46',58,True)
    text(821,40,'MECHANICAL REVIEW      •      48 IN TO MAST      /      NO BUILD RELEASE',29,True,'#a3451b')
    v={k.replace("_HTH","_tread"):b for k,b in v.items()}
    panel(36,112,v,[1,-1.38,.32],[25,0,607],.92,728,1210)
    print('full',flush=True)
    w=read_gauge('gear')
    panel(790,112,w,[.6,-1,.76],[-8,0,110],1.06,792,580)
    s=read_gauge('side_pack')
    t={k:b for k,b in s.items()if not k.endswith('space') and 'cover' not in k and not k.startswith('T8_')}
    panel(1608,112,w|t,[.6,-1,.76],[-8,0,157],.94,694,580)
    text(805,704,'Two reaction beams and low rollers',29,True)
    text(1623,704,'Four outboard battery gauges',29,True)
    text(805,751,'Open frame. Orange rollers sit 2 mm off the floor.',24)
    text(1623,751,'Metal support trial. Terminal retention open.',24)
    panel(789,819,read_gauge('service'),[1.1,-1,.54],[0,0,942],1.42,502,465)
    panel(1308,819,read_gauge('conversion'),[.72,-1,.3],[-60,-261,792],1.13,472,465)
    g=read_gauge('tray_pair')
    panel(1798,819,{k:b for k,b in g.items()if k in ['hi','lo','ordinary','TR_pan','body']},[1,-2,.58],[265,-263,507],3.85,500,465)
    text(806,1305,'Guard service tabs',27,True)
    text(1323,1305,'90 mm shoulder study',27,True)
    text(1812,1305,'Curved jaw trial',27,True)
    text(45,1347,'Parked shroud and arm',30,True)
    text(45,1397,'S46 shell • G46 conversion • mast Z1219.2 mm',24)
    text(805,1378,'Separate CAD studies. Parking restraint, battery retention and fall arrest remain open.',28,False,'#943916')
    text(805,1425,'Transparent eye window and electrical keep-out omitted from projection. No guards hidden.',23)
    q.save(out/'G46.png')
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
