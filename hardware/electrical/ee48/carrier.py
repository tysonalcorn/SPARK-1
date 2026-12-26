from base import *
from itertools import combinations
body=scene('vehicle');load=scene('loaded_D')
old={q['id']for q in rows('cart_mass') if q['id'].startswith('D')}
assert len(old)==32 and old<=body.keys()
body={k:s for k,s in body.items()if k not in old}
D={};mass=[];met=2.70e-6
def add(k,s,m=None,d=met):
 if type(s)==list:s=box(s)
 D[k]=s
 mass.append(dict(id=k,kg=m if m!=None else d*s.Volume(),x=s.Center().x,y=s.Center().y,z=s.Center().z,bounds=raw(bb(s)),basis='allowance' if m!=None else 'aluminium' if d==met else 'steel'))
def cyl(r,h,x,y,z,ax=(0,0,1)):return cq.Solid.makeCylinder(r,h,(x,y,z),ax)
# Native G47 anti-lift clearances at outside edges. Middle extension is integral.
tray=body.get('D0tray',load['D0tray']).fuse(box([-155,325,211,187,341,214]))
# no old fastener mouths required. Retain old profile and empty bores for conservatism.
add('body_plus_2_per_face',[-154,176,220,180,330,299],6.5)
add('base_pad',[-154,176,214,180,330,220],.085)
add('upper_insulation',[-154,176,299,180,330,304],.070)
lid=box([-166,175,304,191,330,307])
for x in [-136,-34,68]:lid=lid.cut(box([x,199,303,x+79,304,308]))
# transverse escape stops below and above module. All front pulling lugs have separate shank and hole gauges.
for x in [-121,89]:
 lug=box([x-14,330,214,x+14,341,303]).cut(cyl(3,11,x,330,277,(0,1,0)))
 for h in [-8,8]:
    u=x+h;v=335.5
    bolt=cyl(2,10,u,v,211).fuse(cq.Solid.makeCone(4,2,2,(u,v,211)))
    tray=tray.cut(bolt);lug=lug.cut(bolt)
    add('lug_flat'+str(u),bolt,d=7.85e-6)
 add('draw'+str(x),lug)
# four capture posts and two supplementary side fences. Left/right rear toes above receiver backstops.
for x in [-159,185]:
 for y in [184,255,315]:
    t=box([x-5,y-5,214,x+5,y+5,304]);k=str(x)+'_'+str(y)
    if y==184:
        if x<0:t=t.fuse(box([-164,170,245,-133,176,291]),box([-164,176,245,-154,179,291]))
        else:t=t.fuse(box([158,170,245,190,176,291]),box([180,176,245,190,179,291]))
    for h in [211,297]:
        bolt=cyl(2,10,x,y,h)
        bolt=bolt.fuse(cq.Solid.makeCone(4,2,2,(x,y,h))) if h==211 else bolt.fuse(cyl(3.5,4,x,y,307))
        tray=tray.cut(bolt);t=t.cut(bolt);lid=lid.cut(bolt)
        add('M4_'+k+'_'+str(h),bolt,d=7.85e-6)
    add('post'+k,t)
add('floor',tray);add('cage',lid)
# Two power-pair gauges with a 27mm centre bend. Each is one 18mm diameter common sleeve, no charge while seated.
for label,h in [('XT90',280),('XT60',241)]:
 bend=cq.Solid.makeTorus(27,9,(183,228,h),(0,0,1)).intersect(box([183,189,h-10,222,228,h+10]))
 p=cyl(9,3,180,201,h,(1,0,0)).fuse(bend,cyl(9,4,210,228,h,(0,1,0)))
 add(label+'_sleeve',p,.055)
 add(label+'_mated_boot_cap',[199,232,h-14,233,297,h+14],.105 if h==280 else .050)
# Cold-only removable lead access. Mating halves occupy the one boot volume. Withdraw vehicle lead before installing the puller.
olddeck=body['D0deck']
body['D0deck']=olddeck.cut(box([204,313,316,228,338,321]))
arc=cq.Solid.makeTorus(24,9,(216,302,304),(1,0,0)).intersect(box([205,302,268,227,338,304]))
lead=arc.fuse(cyl(9,5,216,297,280,(0,1,0)),cyl(9,35,216,326,304))
deckloss=olddeck.cut(body['D0deck'])
write('breakout',[dict(id='deck_open',kg=-deckloss.Volume()*met,x=216,y=325,z=318.5),dict(id='D_stub_plus_edge_protection',kg=.08,x=216,y=320,z=310)])
oldcover=body['Dfore_cover']
body['Dfore_cover']=oldcover.cut(box([203,312,326,229,361,344]))
small=body['Dfore_cover']
body['Dfore_cover']=oldcover.cut(box([203,161,326,229,341,344]))
assert len(body['Dfore_cover'].Solids())==1
def comp(d):return cq.Compound.makeCompound(list(d.values()))
cq.exporters.export(comp(D),str(P/'EE48-cassette.step'))
write('payload',mass)
fixture=dict(list(load.items())[:31])
assert 'coupling89' in fixture
move={'screw','index','lockcheck','crosshead','coupling-121','coupling89'}
fixed={k:v for k,v in fixture.items()if k not in move}
slide={k:s.translate((0,5,0))for k,s in fixture.items() if k in move}
strip=('D0lock','Dgate','Dlid_','Dbeam_screw','Daft_cover','Dfore_cover','Dface_bar')
live={k:v for k,v in body.items()if not k.startswith(strip)}
checks=[];hits=[];bounds={id(v):bb(v)for v in list(body.values())+list(fixture.values())+list(D.values())}
def check(tag,w,b,within=False):
 n=m=l=0
 pairs=combinations(w.items(),2)if within else ((a,c)for a in w.items() for c in b.items())
 for (ka,a),(kb,s) in pairs:
    n+=1
    if not near(wb[ka],bounds[id(s)] if id(s)in bounds else (wb[kb]if within else bb(s))):continue
    m+=1;v=a.intersect(s).Volume()
    if v>.0001:l+=1;hits.append(dict(pass_id=tag,moving=ka,target=kb,mm3=v))
 checks.append(dict(pass_id=tag,pairs=n,boolean=m,overlap=l))
def test(tag,w,b={},within=False):
 global wb
 wb={k:bb(v)for k,v in w.items()};check(tag,w,b,within)
test('self',D,{},True)
test('park',D,body)
test('D_breakout',{'lead':lead},body|D)
cq.exporters.export(comp(D|{'lead':lead,'deck':body['D0deck'],'skin':body['Dfore_cover']}),str(P/'EE48-exit.step'))
for step in [0,4,9,15,21,28,37,50,70,90]:
 test('unplug_'+str(step),{'release_handle':lead.translate((0,step,0))},live|D|{k:t for k,t in body.items()if k.startswith(strip[:2])})
test('guarded_tool',{'pull':box([196,297,263,236,489,297])},live|D|{k:t for k,t in body.items()if k.startswith(strip[:2])})
test('unrelieved',{'lead':lead},{'olddeck':olddeck})
test('bar_while_routed',{'bar':body['Dface_bar']},{'lead':lead})
test('U_access',{'pull':box([142,-483,234,240,-277,302])},{k:t for k,t in body.items()if not k.startswith(('Ulid','Uaft_cover','Ufore_cover','U0SB','U0XT'))})
test('U_narrow',{'pull':box([146,-483,245,237,-277,292])},{k:t for k,t in body.items()if not k.startswith(('Ulid','Uaft_cover','Ufore_cover','U0SB','U0XT'))})
test('uncut_skin',{'lead':lead},{'oldcover':oldcover})
for j in [0,1,5,12,20,30,45,60,80,140,200]:
 test('small_slot_'+str(j),{'cover':small.translate((0,j,0))},{'lead':lead})
 test('skin_slot_'+str(j),{'cover':body['Dfore_cover'].translate((0,j,0))},D|{'lead':lead}|{k:t for k,t in body.items()if k!='Dfore_cover' and not k.startswith('Dlid_M4_')})
test('receiver',fixed,live)
test('crosshead',slide,D)
test('couple_before_unlock',slide|fixed,{k:v for k,v in body.items()if not k.startswith(strip[2:])})
for n in [0,1,3,10,30,45,60,80,100,130,150,165,180,200,225,239,240]:
 w={k:s.translate((0,n,0))for k,s in (slide|D).items()}
 test('out_'+str(n),w,live|fixed)
 if n==240:cq.exporters.export(comp(w|fixed),str(P/'EE48-transfer.step'))
for h in [241,280]:
 # axially separated plug: space for 29mm wide pull head, no knuckles assumed. No captive path past fitted bodywork.
 test('pull_'+str(h),{'axial':box([199,297,h-14,233,490,h+14])},live|D)
for a in [-.35,.35]:
 for n in [0,160,240]:
    w={k:s.rotate((0,253,214),(1,253,214),a).translate((0,n,.25))for k,s in D.items()}
    test('roll_'+str((a,n)),w,live|fixed)
write('fit',checks);write('clash',hits or [dict(pass_id='none',moving='',target='',mm3=0)])
print(len(body),len(D),len(fixture),len(hits),sum(r['kg']for r in mass),[(r['pass_id'],r['overlap'])for r in checks if r['overlap']]);print(hits[:3])
