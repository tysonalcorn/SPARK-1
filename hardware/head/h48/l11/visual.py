"""Original orthographic rendering and isolated gauge check. Run after stack, pods, mesh."""
from pods import *
src,ref,cache,out=map(Path,sys.argv[1:5])
sys.argv=['art.py',str(cache),str(out),'defer']
import art
sys.argv=['visual.py']
p,b,f,s,new,frame=study(src,ref)
p,b,d=merged(p,b)
# Original L10 and L8 meshes are used only for unchanged products.
leaf={k for k in p if k=='T8_L1_leaf'or k.startswith('T9_L1_leaf_')}
changes=frame|s.keys()|leaf|d.keys()
register={r['id']:r['group']for r in rows(Q/'register.csv')}
def material(k):
    if k.startswith('J11_'):
        if k.endswith('_tof'):return 'black'
        if k.endswith('_pcb'):return 'teal'
        if k.endswith('_panel'):return 'ivory'
        if k in {'J11_P9L','J11_P9R'}:return 'slate'
        if k=='J11_shelf':return 'navy'
        return 'navy' if register[k]=='support'else 'steel'
    if k=='A30':return 'ink'
    if k in {'hood','floor'}:return 'teal'
    if k in s:return 'orange' if k.startswith(('pin','keeper','gate'))else 'steel'
    if k.startswith('T8_'):return 'ivory'
    return 'steel'

parts={}
for k,q in p.items():
    if k=='H9_GL_guard_PC'or k.startswith('G25_')and k.endswith(('_tool','_sweep')):continue
    if k in art.model and k not in changes:
        t,c=art.model[k]
        parts[k]=(t,'navy'if k.startswith('N9_door')else c)
    else:parts[k]=(art.tri(q),material(k))
print('Rendered records',len(parts))
def sub(test):
    return [v for k,v in parts.items() if test(k)]
art.view('full',parts.values(),(1,-.61,.235),(0,-26,653),1.04,1040,1630)
art.view('front',sub(lambda k:k in {'J11_N','J11_shelf','LaserF','J11_shelf0','J11_shelf1'} or k.startswith(('J11_N','CF'))),
         (1,.42,-.31),(225,0,505),7.1,1080,860)
art.view('side',sub(lambda k:k.startswith(('J11_SL','J11_TL'))),(.31,1,-.19),(-4,169,470),10.9,1150,815)
art.view('cliff',sub(lambda k:k.startswith(('J11_FL','J11_P9L'))),(.84,-.41,-.89),(264,218,160),6.1,1150,830)
art.view('bridge',sub(lambda k:k in {'J11_N','J11_shelf','J11_shelf0','J11_shelf1'} or k.startswith('J11_N')or k in new and not k.startswith(('Fit_','Aft','Rear','LaserR','CR'))),
        (.57,1,.43),(154,0,610),2.76,1110,995)
# A removable cap comparison tool. Never travels with the vehicle.
check=box(226,340,-202,-116,458,502).cut(box(230,336,-198,-120,457,498))
check=one(check)
mount.pack({'cap_gauge':(check,'inspection','')},Q/'cap.zip')
scene=Scene(p,b)
results=[]
for dz in range(0,151,5):
    q=check.translate((0,0,dz))
    hits=scene.check(q)
    results.append(dict(z=dz,hits=len(hits),other=' '.join(sorted(hits)),volume=round(sum(hits.values()),6)))
emit(Q/'cap.csv',results)
print('Cap hits',[u for u in results if u['hits']][:4])
tray=sub(lambda k:k=='TR_pan'or k=='J11_shelf'or k=='LaserF'or k.startswith(('J11_N','CF')))
art.view('tray',tray+[(art.tri(check),'teal')],(1,.33,.64),(257,-144,490),2.45,1140,805)
# Unpowered axial transfer endpoint. No figure of a supported or authorized lift.
skip=leaf|{'gate_L','gate_R','gatebolt_L','gatebolt_R','stop_front_1','stop_front_-1'}
draw=[]
for k,(t,c)in parts.items():
    if k in skip or b[k][2]>638 or b[k][3]<-20 or b[k][1]>132 or b[k][4]<-132:continue
    if s.get(k)=='swap':t=t+np.array([405.,0,0],'f')
    draw.append((t,c))
for k,q in f.items():
    draw.append((art.tri(q if k=='support'else q.translate((405,0,0))),'slate' if k=='support'else 'orange'))
art.view('draw',draw,(.30,-1,.19),(302,0,340),1.69,1520,970)
with zipfile.ZipFile(D/'neck/fixture.zip')as z:
    objs=solids(z,'parts')
    regs=rows(D/'neck/register.csv')
print('Fixture parts',len(objs),len(regs))
stays=[(art.tri(q),'teal'if 'A5'not in r['id']else 'orange')for q,r in zip(objs,regs,strict=True)]
stays+=sub(lambda k:k.startswith(('K10_','N9_M','N9_shim','L_base')))
art.view('neck',stays,(.63,1,.76),(0,-6,837),2.6,1360,955)
