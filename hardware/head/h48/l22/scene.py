from core import *
import pickle
D=unpack('vehicle');B=unpack('bench')
same=set(D)&set(B)
zones=unpack('finish')
war={k.split('__')[0]for k in zones}
pan=D['1101-TR_pan']
orange=box(343,350,-316,-126,459,477)
tray={'1101-TR_pan__1__navy':pan.cut(orange),'1101-TR_pan__2__orange':pan.intersect(orange)}
assert abs(sum(vol(q)for q in tray.values())-vol(pan))<.01
export('tray-mask',tray)
war.add('1101-TR_pan')
def read(s):return dict(zip(Path(s+'.txt').read_text().splitlines(),cq.Shape.importBrep(s+'.brep').Solids(),strict=True))
idx={r['id']:r['group'] for r in csv.DictReader(open('s43-zones.csv'))}
colors={r['id']:r['sRGB'] for r in csv.DictReader(open('colors.csv'))}
cols={r['id']:r['rgb'] for r in csv.DictReader(open('palette.csv'))}
cs={'navy':'20355A','ivory':'F0E3CE','orange':'F77318','graphite':'151D2C','alloy':'8B9BAE'}
def style(k):
    root=k.split('__')[0];a,s,r=root.partition('-');n=r if a.isdigit() else root
    v=cols.get(n,colors.get(n,'90A0B1'))
    if '__' in k:v=cs[k.split('__')[-1]]
    elif n.startswith('D14_'):v='F77318'if 'accent'in n else '20355A'
    elif n in ('G28_U_channel','G23_palm'):v='F0E3CE'
    elif n.startswith(('T9_','G2_','N9_','P6_M3','H9_cheek','S5_cap','R5_button','R5_pickup','R5_screw','E5_M','C7_M')):v='303A4B'
    elif n.startswith('H9_opticV_bars')or n.startswith('H9_IR_cheek_bar')or n=='H9_opticV_482_LED':v='LED'
    elif n=='H9_GV_opal':v='OPAL'
    elif n=='H9_GL_guard_PC':v='PC'
    elif n=='H9_IR_lens_front':v='LENS'
    elif n=='H9_IR_accent':v='B57227'
    elif n=='H9_IR_privacy_disc':v='A65522'
    elif n=='H9_IR_front_bezel' or n=='H9_IR_inner_liner':v='141A29'
    elif n=='H9_opticV_482_push':v='192237'
    elif n.startswith('H9_IR_power_LED'):v='FF8827'
    elif n in ['grid','T_cap','Y_plate','T_plate','housing']:v='456078'
    elif n.startswith(('bench_cable','plug','lower','upper0','upper1','upper2','upper3','motor','termination')):v='1A916E'
    elif n=='ME2131':v='883F6C'
    return v.upper()
def src(k):
    root=k.split('__')[0];a,s,r=root.partition('-');n=r if a.isdigit()else root
    removable=(idx.get(root)=='08-shell' or n.startswith(('R9_','V25_','H9_panel','H9_skin','H9_lid','H9_cheek','N9_','G2_','R5_','C7_','E5_','S5_','H12_','H9_S04_visor','H9_O12_hood_tape','H9_GL_guard')))
    if a in ('1654','1704','1786','1790','1794','1798','1788','1792','1796','1800'):return 'analysis',False
    if root in same:return 'shared',removable
    if root in B:return 'bench',removable
    if root in D:return 'vehicle',removable
    return 'bench_lead'if n.startswith(('bench_cable','plug'))else 'vehicle_lead',False
rows=[]
L={k:q for k,q in (D|B).items()if k not in war}|zones|tray|read('rotary')|read('exit')
with open('studio.dat','wb')as f:
    for i,(k,q) in enumerate(L.items()):
        g,h=src(k);s=style(k)
        rows.append(dict(feature=k,root=k.split('__')[0],assembly=g,cover=int(h),colour=s,release=0))
        if g=='analysis':continue
        if i%250==0:print(i,k)
        verts,faces=q.tessellate(.025,.13 if g=='shared'else .20)
        xyz=np.array([v.toTuple()for v in verts],dtype='f')
        pickle.dump((k,g,h,s,xyz,np.array(faces,dtype='i')),f,protocol=5)
save('studio-index',rows)
print(len(L),len(D),len(B),len(same))
