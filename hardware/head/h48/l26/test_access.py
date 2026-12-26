"""S47 - sleeve extraction, tools, rotation and R47 cable witnesses."""
from fit import *
D=unpack('base');V=unpack('S47')
S={k:q for k,q in V.items()if not remove(k)}|D
assert len(set(D)&set(V))==8

G={};A=[]
def add(k,q,name='access',exclude=(),pool=S,show=False):
 if show:G[k]=q
 A.append(dict(group=name,**check(k,q,pool,exclude)))
for i in range(4):
 for j,y in enumerate((-6,6)):
    k='L%d_bushing%d'%(i,j);scr='L%d_M4x16_%d'%(i,j);a=at(i)
    for d in [0,.1,.2,.3]:
        tip=rz(cx(145.6,146.1,y+d,923.8,2.35),a)
        add(k+'tip'+str(d),tip,'fillet',pool={k:S[k]})
        h=rz(cx(140.5,146.1,y+d,923.8,2),a)
        add(k+'body'+str(d),h,'shank',pool={k:S[k]})
    add(k+'sweep',rz(cx(r+6,145.1,y,923.8,3.2).fuse(cx(145.1,172,y,923.8,4.6)),a),'sleeve',(k,scr))
    add(k+'screw',rz(cx(130.1,146.1,y,923.8,2).fuse(cx(145.6,146.1,y,923.8,2.35),cx(146.1,175.1,y,923.8,3.61)),a),'screw',(scr,))
    add(k+'tool',rz(cx(146.1,178,y,923.8,3.8).fuse(cx(178,316,y,923.8,3.1),cx(316,388,y,923.8,12)),a),'tool',(scr,))
save('panels-test',A);A=[]
for k,q in D.items():
 if k.startswith("brake_B6"):
    x,y,z,X,Y,Z=bb(q);p=cz((X+x)/2,(Y+y)/2,Z-.01,1100,4.8)
    # height of modeled socket relieved locally, early path pre-head
    pool={n:t for n,t in D.items()if n not in ('keeper_crown','wheel_162_blank','load_pilot','MSGA1_18_blank')}
    add(k+'upper',p,'late_brake',(k,))
    add(k+'assembly',p,'early_brake',(k,),pool)
    add(k+'insert',cz((X+x)/2,(Y+y)/2,z,1060,3),'early_shank',(k,),pool)
 if k.startswith('jaw_M6'):
    x,y,z,X,Y,Z=bb(q);p=cz((X+x)/2,(Y+y)/2,706,z+.01,4.8)
    add(k+'under',p,'late_tool',(k,))
    add(k+'assembly',p,'early_tool',(k,),D)
    add(k+'insert',cz((X+x)/2,(Y+y)/2,756,Z,3),'early_shank',(k,),D)
 if k.startswith('seat_M5'):
    x,y,z,X,Y,Z=bb(q)
    pool={n:t for n,t in D.items()if n in ('drilled_plate','housing_seat') or n.startswith('seat_M5')}
    p=cz((X+x)/2,(Y+y)/2,884,1040,4)
    add(k+'top',p,'early_seat',(k,),pool)
    add(k+'installed',p,'late_seat',(k,))
save('tools-final',A);A=[]
def bent(R,rad,h,angle):
    z=h-R
    p=cq.Workplane('YZ').moveTo(0,864.2).lineTo(0,z).radiusArc((R,h),R).lineTo(67,h).wire().val()
    return rz(cq.Workplane('XY',origin=(0,0,864.2)).circle(rad).sweep(p).val(),angle)
for a in (0,90,180,270):
 for rad in (4.25,5.0,6.5):
    k='trunk_%d_%.2f'%(a,rad);p=bent(47,rad,1024,a)
    add(k,p,'trunk',show=rad==4.25)
 for h in [1024,1021,1027]:
    k='idc_%d_%d'%(a,h)
    add(k,rz(box(-7,7,67,123,h-7.3,h+7.3),a),'IDC',show=h==1024)
    add(k+'plus',rz(box(-8,8,66,124,h-8.3,h+8.3),a),'IDC_plus1')
add('unplugged_13',cz(0,0,864.2,985,6.5),'through',show=True)
add('IDC_through',box(-7,7,-7.3,7.3,864.2,969),'through',show=True)
F=cz(0,0,812.4,856,11).fuse(cz(0,0,856,864.2,4.95),drill(cz(0,0,848.5,850.8,22),17.5,848,851,2.7,3))
add('flanged_QS1',F.clean(),'rotary',show=True)
for d in [0,5,15,30,45,60,75,90,110,140]:
    add('ring_%d'%d,F.translate((0,0,-d)),'drop')
save('wires-final',A);save_cad('feeds',G)
