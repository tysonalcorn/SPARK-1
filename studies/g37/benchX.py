"""N20 bench interface X. Deliberately separate from the retained A30 path."""
from common import *
v=stock()
def readview(code):
    return view(out/'revisionB.zip',code,[r['id']for r in read(out/'revisionB.csv')if r['view']==code])
a=readview('initial')
swap={r['id']for r in read(g/'results/carrier.csv')if r['scope']=='swap'}
remove={'gate_L','gate_R','gatebolt_L','gatebolt_R','stop_front_-1','stop_front_1'}
tow={'fork_tip','tow_224','tow_244','pin','keeper','keeper_nut','serpentine','SLW_slider'}
old={k:q for k,q in (v|a).items()if k not in swap|tow|remove and k!='T8_L1_leaf' and not k.startswith('T9_L1_leaf_')}
new={}
# 278 external, 274 mm internal. Four mounting lands outboard of padded
# cells. Separate padded-envelope exclusion protects through hardware.
t=B(-115,163,-94,94,249,339).cut(B(-113,161,-92,92,251,340))
lid=B(-115,163,-94,94,339,341)
bar=B(163,169,-94,94,285,320).fuse(B(168,197,-12,12,300,310)).cut(tube(185,0,298,4.6,14))
for h in [-1,1]:
    y=90.25*h
    for x in [-97,140]:
        t=t.fuse(B(x-8,x+22,*sorted((87*h,94*h)),251,339)).cut(tube(x,y,326,2,16))
        lid=lid.cut(tube(x,y,338,2.25,5))
        new[f'lid_{h}_{x}']=tube(x,y,329,2,12).fuse(tube(x,y,341,3.61,4))
    for z in [290,315]:
        def ax(xx,r,span):return cylinder((xx,y,z),(1,0,0),r,span)
        t=t.cut(ax(151,2,13))
        bar=bar.cut(ax(162,2.25,9))
        new[f'coupler_{h}_{z}']=ax(153,2,16).fuse(ax(169,3.61,4))
    new['strain_'+str(h)]=B(66,255,*sorted((18*h,64*h)),346,402)
new['tray']=t
new['lid']=lid
new['bar']=bar
new['padded']=B(-112,158,-86.55,86.55,251,337.74)
new={k:single(q.clean())for k,q in new.items()}
draw={k:a[k]for k in sorted(tow)}
for k in ['pin','keeper','keeper_nut']:draw[k]=a[k].translate((28,0,0))
# Move clevis and pin together. Keep guide and indexing pitch untouched.
nose=a['fork_tip'].translate((28,0,0)).intersect(B(160,208,-14,14,280,330))
draw['fork_tip']=single(nose.fuse(a['fork_tip'].intersect(B(207,270,-14,14,280,330))).clean())
# Raise the top returns, keep old shoe datum and two anchor centers.
# End fingers act on the outboard tray only, outside the padded Y envelope.
mount={}
for n,h in [('R',-1),('L',1)]:
    def part(x,X,y,Y,z,Z):return B(x,X,*sorted((y*h,Y*h)),z,Z)
    k='cage_'+n
    c=a[k].cut(part(549,575,60,96,248.5,320),part(139,575,69,96,337,345))
    c=c.fuse(part(140,587,96,103,331,355),part(140,587,70,97,349,355),
      part(572,587,96,103,229,344),part(573,587,80,103,229,248.5),part(571,584,88,97,248.5,281))
    mount[k]=single(c.cut(cylinder((185,95*h,283),(0,h,0),6,13)).clean())
    # Preserve the anchor bores and rear seat. Lengthen the straight
    # forward runner before the original gate drillings, then move gate.
    name='runner_'+n
    rail=a[name]
    lead=rail.intersect(part(104,142,45,74,220,290))
    tail=rail.intersect(part(-130,104,45,74,220,290))
    mid=rail.intersect(part(103,105,45,74,220,290))
    e=extent(mid)
    assert abs(mid.Volume()-np.prod(e[3:]-e[:3]))<.001
    mount[name]=single(tail.fuse(box(e[:3],e[3:]+[28,0,0]),lead.translate((28,0,0))).clean())
    # Open the stationary arches above the new lid. Registration to chassis
    # remains unchanged. Replacement binder finish and flex remain open.
    for k in ['arch_'+str(h),'liner_'+str(h)]:
        q=a[k]
        x=28*h
        z=336 if k.startswith('liner')else 338
        b=extent(q)
        c=q.intersect(B(x-12,x+12,-115,115,217,z))
        cap=q.intersect(B(x-12,x+12,-115,115,z,355)).translate((0,0,13))
        for sign in [-1,1]:
            u,w=(95,98) if k.startswith('liner')else (98,110)
            c=c.fuse(part(x-10,x+10,u,w,z-.1,z+13.1) if sign==h else B(x-10,x+10,*sorted((sign*u,sign*w)),z-.1,z+13.1))
        mount[k]=single(c.fuse(cap).clean())
# Existing front screws are removed. Their lead-in holes still need
# flush plugs or replacement tongue. No movable station stop crosses X.
fixed={k:q for k,q in old.items()if not k.startswith(('front_1_','front_-1_'))}|mount
rows=[]
screen('replacement mounts',mount,fixed,rows)
screen('carrier',new,new,rows)
latch={k:a[k].translate((28,0,0))for k in sorted(remove)}
closed=fixed|new|latch
screen('parked gate',latch,closed,rows)
screen('closed aperture',new,closed,rows)
for h,n in [(-1,'R'),(1,'L')]:
    passway=cylinder((170,60*h,233.5),(1,0,0),3,210)
    screen('inside socket 0.5',{'driver_'+n:passway},closed|draw,rows)
    screen('outside gate head',{'driver_'+n:passway.translate((.51,0,0))},closed|draw,rows)
    moving_head=cylinder((170.51,60*h,233.5),(1,0,0),4.25,54)
    screen('gate screw withdrawal',{'M5_'+n:moving_head},closed|draw,rows)
    screen('foot exit',{'gate_'+n:B(164,342,*sorted((48*h,72*h)),228,282)},fixed|new|draw,rows)
# Frame behind the gate is absent through service only. Check projections.
pinless={k:q for k,q in (closed|draw).items() if k not in ['pin','keeper','keeper_nut']}
screen('pin entry',{'stem':tube(185,0,276,4,126),'head':tube(185,0,320,7,82)},pinless,rows)
screen('keeper',{'drive':cylinder((185,-179,283),(0,1,0),3,172),'socket':cylinder((185,5,283),(0,1,0),4.25,174)},pinless|{'pin':draw['pin']},rows)
release=[]
for stage,dx,z in [('seated',0,0),('overlap',185,-.5),('received',405,-.3)]:
    sc={k:q.translate((dx,0,z))for k,q in new.items()}
    sc.update({k:q.translate((dx,0,0))for k,q in draw.items()})
    bench={k:q for k,q in fixed.items() if not k.startswith(('lock_','tongue'))}if stage=='overlap'else fixed.copy()
    for k in ['follower','collar']:
        bench[k]=a[k].translate((0,8*(-1)**min(dx//15,26)-8,0))
    if stage=='received':
        bench['park_up']=a['park_up'].translate((0,0,-34))
        bench['cross_up']=a['cross_up'].translate((0,0,-34))
    screen(stage,sc,sc|bench,rows)
    if stage=='received':
        screen('old forward stops at 405',sc,{k:q for k,q in a.items() if k.startswith(('front_1_','front_-1_'))},rows)
# Conservative straight movement bands at actual Y. Include shifted nose.
for k in ['tray','lid','padded','strain_1','strain_-1','bar','coupler_1_290','coupler_-1_290','lid_1_-97','lid_-1_-97']:
    q=new[k]
    bb=extent(q)
    screen('axial envelope',{k:box(bb[:3],bb[3:]+[405,0,0])},fixed,rows)
save(out/'station-X.csv',rows)
for r in rows:
    if r['hits']:print(r,flush=True)
# Internal study reference solids, no complete unit represented.
take={k:a[k]for k in ['tongue','cage_M8_L_337','cage_M8_R_337','cage_M8_L_543','cage_M8_R_543','portal','axial_keep','cotter','collar','follower','barrel_cap','park_up','cross_up']}
write_views(out,'benchX',{'dock':take|mount|new|draw|latch})
