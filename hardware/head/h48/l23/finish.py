from core import *
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
D=unpack('bench')
zones={};log=[];finish=[]
def vv(q):
    s=GProp_GProps();BRepGProp.VolumeProperties_s(q.wrapped,s,1e-8)
    return abs(s.Mass())
panels=['H9_panel_3','H9_panel_5','H9_panel_7','C7_blind_panel','E5_fascia','S5_upper','S5_lower','R5_panel_2','R5_panel_6']
bands=[('navy',33,66,1072.2,1115.2),('orange',29,31.4,1082,1115.2),('navy',33,53,1064.5,1071.55),('orange',66.5,85.4,1072.2,1115.2),('navy',85.85,113,1072.2,1115.2),('navy',80,108,1019,1034),('navy',109.5,119,1019,1034),('graphite',80,119,1008,1011.8),('navy',63.8,136,1116,1133.3),('orange',27,63.2,1116,1133.3)]
def masks(k):
    if k.startswith(('J23_shell','N9_door')):
        for z,Z,c in [(919.5,923.7,'orange'),(934,967,'graphite'),(967,969.1,'alloy')]:
            yield box(-175,175,-175,175,z,Z),c,'lathe',0,360,z,Z
    elif k in panels:
        for sign in (-1,1):
            for c,i,j,z,Z in bands:
                a,b=sorted([i*sign,j*sign])
                yield cq.Solid.makeCylinder(210,Z-z,(0,0,z),(0,0,1),b-a).rotate((0,0,0),(0,0,1),a),c,'sector',a,b,z,Z
    elif k=='H9_IR_lip':
        yield cx(178,186,0,1054.7,59.1).cut(cx(177,187,0,1054.7,57.55)),'alloy','annulus X',57.55,59.1,178,186
    elif k=='H9_Integral_antenna_cap':
        yield box(-120,-65,-55,-20,1208,1211),'orange','tip',0,0,1208,1211
    elif k=='H9_Flexible_antenna_stem':
        for z in [1150,1161,1172,1183,1194]:
            yield box(-120,-65,-55,-20,z,z+1.6),'navy','mast',0,0,z,z+1.6
default={'H9_IR_lip':'navy','H9_Integral_antenna_cap':'ivory','H9_Flexible_antenna_stem':'graphite'}
for k,q in D.items():
    if not (k in panels or k in default or k.startswith(('J23_shell','N9_door'))):continue
    orig=vv(q);cur=q;p=[]
    for m,code,mode,a,b,z,Z in masks(k):
        if not overlap(bb(m),bb(q)):continue
        u=q.intersect(m)
        if not u.Solids()or vol(u)<1e-6:continue
        cur=cur.cut(m)
        finish.append(dict(id=k,colour=code,mode=mode,start=a,end=b,low=z,high=Z,release=0))
        p.extend((t,code)for t in u.Solids())
    p.extend((t,default.get(k,'navy'if k.startswith('J23_shell')else'ivory'))for t in cur.Solids())
    diff=sum(vv(t)for t,c in p)-orig
    fails=sum(not t.isValid()for t,c in p)
    print(k,len(p),diff,fails)
    log.append(dict(id=k,before=orig,n=len(p),delta=diff,bad=fails,area_bound_mm2=q.Area(),release=0))
    for j,(s,c)in enumerate(p):zones[k+'__'+str(j)+'__'+c]=s
save('colour-split',log);save('masks',finish)
assert max(abs(row['delta'])for row in log)<.03 and not any(r['bad']for r in log)
export('finish',zones)
cs={'navy':'20355A','ivory':'F0E3CE','orange':'F77318','graphite':'151D2C','alloy':'8B9BAE'}
ass=cq.Assembly(name='SPARK_L23_reference_finish')
for k,t in zones.items():
    col=cs[k.split('__')[-1]]
    ass.add(t,name=k,color=cq.Color(*(int(col[a:a+2],16)/255 for a in [0,2,4]),1,True))
ass.export('finish.step')
print('total',len(zones))
