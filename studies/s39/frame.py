"""S39. Freestanding geometry only. A rated anchored bench and separate catch are prerequisite holds."""
from core import *
cache=Path(sys.argv[1])
f=choose(cache,lambda k,b:k.startswith(('rib-10_L_','beam-L1_0_','Fit_T8_U1_front_','Fit_IO14_S_skin_','C38_','F38_','D38_')) or k=='rib-10' or (k.startswith(('T9_U0_','T9_U1_')) and k.endswith(('_M3','_clip'))) or (k.startswith('J11_') and k.endswith('_panel')))
p={}; groups={}; mass={}; tests=[]; tset=[]
def add(k,s,g,d):
    assert k not in p
    assert len(s.Solids())==1 and s.isValid(),k
    p[k]=s.Solids()[0];groups[k]=g;mass[k]=d
def mir(s,i,j):
    a=s if i==-1 else s.mirror('YZ')
    return a if j==1 else a.mirror('XZ')
face=next(a for a in f['rib-10'].Faces() if a.Center().y < -114.9)
def stock(axis,x,y,z,L):
    a=cq.Solid.extrudeLinear(face.outerWire(),face.innerWires(),(0,L,0)).translate((62,115,-415))
    if axis!='Y':a=a.rotate((0,0,0),(0,0,1) if axis=='X' else (1,0,0),-90 if axis=='X' else 90)
    return a.translate((x,y,z))
plate=box(-150,-150,175.3,150,150,188)
for i,j in product([-1,1],repeat=2):
    x,y=62*i,125*j
    k=f'{i}_{j}'
    plate=plate.cut(cyl(i*130,j*130,174,190,10.5)).cut(cyl(x,y,174,189,5.6)).cut(cyl(x,y,174,182,10))
    add('post'+k,stock('Z',x,y,208,657).cut(cyl(x,y,207,226,5)),'frame',2.7)
    add('floor_M5_'+k,cyl(x,y,182,222,5).fuse(cyl(x,y,177,182,8.5)),'base',7.85)
add('bench_plate',plate,'base',2.70)
for j in [-1,1]:
    a=stock('X',-110,j*125,198,220)
    for i in [-1,1]:a=a.cut(cyl(62*i,125*j,187,209,5.6))
    add('skid'+str(j),a,'base',2.7)
for z in [218,415,855]:
    for i in [-1,1]:
        add(f'rib_{i}_{z}',stock('Y',62*i,-115,z,230),'frame',2.7)
        add(f'beam_{i}_{z}',stock('X',-52,125*i,z,104),'frame',2.7)
for path,prefix,levels,baseAbove in [('rib','rib-10_L_',[218,415,855],False),('beam','beam-L1_0_',[218,415,855],True),('heel','beam-L1_0_',[198],True)]:
    for z,i,j in product(levels,[-1,1],[-1,1]):
        for k,a in f.items():
            if not k.startswith(prefix):continue
            if (z==218 or (z==415 and path=='beam') or z==198)!=baseAbove:a=a.mirror('XY',(0,0,415))
            if path=='heel':a=a.mirror('YZ',(-62,0,0))
            a=mir(a,i,j).translate((0,0,z-415))
            add(f'{path}_{z}_{i}_{j}_'+k[len(prefix):],a,'bracket',2.7 if k.endswith('gusset') else 7.85)
for k,v in f.items():
    if k.startswith(('Fit_T8_U1','Fit_IO14_S','J11_')):add(k,v,'panel',1.27)
    if not k.startswith('T9_'):continue
    add(k,v,'skin_hardware',7.85)
    if k.endswith('_clip'):continue
    b=bb(v);x,z=(b[0]+b[3])/2,(b[2]+b[5])/2
    sign=1 if b[1]>0 else -1
    tag=k[3:-3]
    def side(s):return s if sign==1 else s.mirror('XZ')
    def yy(y,Y,z,d):return rod((x,y,z),(0,1,0),d,Y-y)
    a=box(x-7.8,135,z-15,x+7.8,166.36,z+15).cut(yy(153,167,z,3.0)).cut(yy(161.7,167,z,6.6))
    for d in [-9.5,9.5]:
        Z=z+d
        a=a.cut(yy(134,167,Z,5.6)).cut(yy(159.5,167,Z,10.8))
        m=yy(129.5,159.5,Z,5).fuse(yy(159.5,162.25,Z,9.32))
        n=f['rib-10_L_wall_nut'].mirror('XZ',(0,125,0)).translate((x+62,0,Z-394.5))
        suffix=tag+'_'+str(int(d))
        add('spacer_M5_'+suffix,side(m),'mount',7.85)
        add('spacer_nut_'+suffix,side(n),'mount',7.85)
        tset.append(('M5 tab',suffix,side(yy(162.25,255,Z,9.5)),['panel','skin_hardware']))
    # M4 x 25 stud threads 9 into the back. Its projecting end spans the two core walls.
    # Clear through both walls, independent of sliding friction of the pair of T nuts.
    a=a.cut(yy(133,149,z,4))
    post='post'+str(int(x/62))+'_'+str(sign)
    p[post]=p[post].cut(side(yy(114,136,z,4.60))).Solids()[0]
    assert p[post].isValid()
    add('stop_'+tag,side(yy(119,144,z,4)),'stop',7.85)
    add('tab_'+tag,side(a),'tab',2.70)
    tset.append(('M3 cover',tag,side(yy(168.95,255,z,5.6)),[]))
for k,v in f.items():
    if k.startswith(('F38_face','C38_plate','C38_dump','C38_plugs'))or not k.startswith(('F38_','C38_','D38_')):continue
    if k.startswith(('F38_lug','F38_foot','F38_screw','F38_column','F38_b_')):continue
    add(k.replace('38','39'),v,'controller' if k.startswith(('D38','C38')) else 'carrier',0 if k.startswith('C38')else 7.85)
def socket(d,z,h):
    return cq.Workplane('XY',origin=(0,0,z)).polygon(6,d/np.cos(np.pi/6)).extrude(h).val()
def flat(d,L):
    # pgb landing and 90 degree taper gauge. Hex depth is a tool witness only.
    return cyl(0,0,0,.3,d*2).fuse(cone(0,0,.3,.3+d/2,2*d,d),cyl(0,0,.3+d/2,L,d)).cut(socket({4:2.5,5:3}[d],-.1,1.6))
def down(s):return s.rotate((0,0,0),(1,0,0),180)
for i in [-1,1]:
    y=i*63
    foot=box(-74,y-9.525,425,32,y+9.525,429).fuse(box(32,y-15.875,425,50,y+15.875,429)).clean()
    foot=foot.cut(cyl(-62,y,424,430,5.6),cone(-62,y,426.4,429.4,5.6,11.6))
    add(f'F39_screw{i}',down(flat(5,10)).translate((-62,y,428.90)),'carrier',7.85)
    lug=box(32,y-15.875,405,52,y+15.875,425).cut(rod((31,y,415),(1,0,0),5.6,22))
    for a in [-9,9]:
        lug=lug.cut(cyl(41,y+a,404,426,4))
        foot=foot.cut(cyl(41,y+a,424,430,4.5),cone(41,y+a,426.85,429.35,4.5,9.5))
        add(f'F39_lugbolt_{i}_{a}',down(flat(4,12)).translate((41,y+a,428.90)),'carrier',7.85)
    col=box(14,y-9.525,429,33.05,y+9.525,525)
    for x in (18.6,28.4):
        col=col.cut(cyl(x,y,428,441,4),cone(x,y,440.99,442.0,3.3,.01))
        foot=foot.cut(cyl(x,y,424,430,4.5),cone(x,y,424.65,427.15,9.5,4.5))
        add(f'F39_b_{i}_{x}',flat(4,12).translate((x,y,425.10)),'carrier',7.85)
    for z in [446,510]:
        col=col.cut(rod((12,y,z),(1,0,0),5,18),cq.Solid.makeCone(2.1,.01,1.27,(29.99,y,z),(1,0,0)))
    for desc,v in [('foot',foot),('column',col),('lug',lug)]:add(f'F39_{desc}{i}',v,'carrier',2.70)
def xx(x,X,y,z,d):return rod((x,y,z),(1,0,0),d,X-x)
a=box(8,-103,429,14,112,535)
for y,z in product([-76,86],[436,528]):a=a.cut(xx(7,15,y,z,4))
for y,z in product([-63,63],[446,510]):
    a=a.cut(xx(7,15,y,z,5.6)).cut(cq.Solid.makeCone(5.60,2.8,2.8,(7.8,y,z),(1,0,0)))
    add(f'face_M5_{y}_{z}',flat(5,16).rotate((0,0,0),(0,1,0),90).translate((8.1,y,z)),'carrier',7.85)
add('carrier_plate',a,'carrier',2.70)
for i,(k,v)in enumerate(p.items()):test(tests,'seat',k,v,dict(list(p.items())[:i]))
for op,k,v,omit in tset:test(tests,op,k,v,{n:s for n,s in p.items()if groups[n]not in omit})
save('seat',tests)
save('parts',[dict(id=k,group=groups[k],bounds=txt(bb(s)),cm3=round(s.Volume()/1000,5),density_g_cm3=mass[k] or 'gauge',solid_g=round(s.Volume()*mass[k]/1000,4)if mass[k] else 'unknown')for k,s in p.items()])
print(len(p),sum(r['narrow']for r in tests),sum(r['hits'] for r in tests),flush=True)
writezip(p,'Fixture39')
check=readin(D/'parts.csv',D/'Fixture39.zip')
print('reimported',len(check))
