"""Fixed N40 lower module. Fit, access and captured-load study only."""
from cadkit import *
take={}
layers={}
def add(k,q,group,material,density=0,kg=None):
    q=q.clean()
    assert len(q.Solids())==1 and q.isValid(),k
    assert k not in take
    take[k]=q.Solids()[0]
    layers[k]=dict(id=k,group=group,material=material,kg=round(kg if kg is not None else vol(q)*density*1e-6,7),
                  center=fmt(q.Center().toTuple()),bounds=fmt(mm(q)),release=0)
def poly(x,y,z,c,th):
    return cq.Workplane('XY',origin=(x,y,z)).polygon(6,c/math.cos(math.pi/6)).extrude(th).val()
def csk(x,y,z,d,l):
    return rod(x,y,z-l,d/2,l-d/2).fuse(cq.Solid.makeCone(d/2,d,d/2,(x,y,z-d/2))).cut(poly(x,y,z-d*.4,d*.6,d))
def ring(x,y,z,OD,ID,t):return rod(x,y,z,OD/2,t).cut(rod(x,y,z-1,ID/2,t+2))
def lock(x,y,z,d,t):
    return poly(x,y,z,8 if d==5 else 10,t).cut(rod(x,y,z-1,d/2,t+2))
def soft(k,x,X,y,Y,z,Z):
    add(k,box(x,X,y,Y,z,Z),'fit liner','insulation reserve',.65)
def bump(x,X,y,Y,z,Z,r):
    return cq.Workplane('YZ',origin=(x,(y+Y)/2,(z+Z)/2)).rect(Y-y,Z-z).extrude(X-x).edges('|X').fillet(r).val()
# Fixed non-moving pack. Use full 300 x 171 x 144 tolerance budget.
low,decktop=232,238.35
pack=box(-111,189,-85.5,85.5,244,388)
deck=box(-117.5,195.5,-86,86,low,decktop)
removed=set()
for j,i in enumerate((-1,1)):
    x=i*62
    rail='rib-0'+str(j)
    cross='tie'+str(i)
    q=body[rail]
    b=body[cross]
    for s,n in [(-1,'R'),(1,'L')]:
        y=60*s
        removed.update(['B24_nut_'+n+str(j),'B24_M5x10_'+n+str(j)])
        suffix=f'{i}_{n}'
        # clearance bore through the rib. Steel screw engages solid metal below it.
        b=b.cut(rod(x,y,196,3,13))
        q=q.cut(rod(x,y,207,6.5,22))
        deck=deck.cut(rod(x,y,231,3.3,8),cq.Solid.makeCone(3.3,6.3,3,(x,y,235.35)))
        add('bush_'+suffix,ring(x,y,208,12,6.6,24),'core','6061 tube gauge',2.70)
        add('seat_'+suffix,csk(x,y,decktop,6,40),'deck','M6 x 40 CSK',7.85)
    add(rail,q,'core','slotted 20 x 20 with local clearance',2.70)
    add(cross,b,'core','S33 7075 tie with blind taps',2.81)
    removed.update((rail,cross))
# Two independent top bridges. Sleeves set compression. No threaded surface beside PVC.
for x in (-30,30):
    top=box(x-12.7,x+12.7,-103,103,392,398.35)
    for s in (-1,1):
        y=s*94.5; name=f'{x}_{s}'
        deck=deck.fuse(box(x-12.7,x+12.7,*sorted((s*84,s*103)),low,decktop))
        deck=deck.cut(rod(x,y,230,3.3,12))
        top=top.cut(rod(x,y,390,3.3,12))
        add('column_'+name,ring(x,y,decktop,12.7,6.6,153.65),'hoop','6061 spacer',2.70)
        add('hoopbolt_'+name,rod(x,y,218.35,3,180).fuse(rod(x,y,398.35,5,6)).cut(poly(x,y,401.35,5,4)),'hoop','M6 x 180 steel socket gauge',7.85)
        add('washer_'+name,ring(x,y,230.4,12,6.4,1.6),'hoop','M6 washer',7.85)
        add('nut_'+name,lock(x,y,224.4,6,6),'hoop','M6 locking nut envelope',7.85)
        soft('sidepad_'+name,x-12,x+12,*sorted((s*85.5,s*88.15)),248,384)
    add('bridge_'+str(x),top,'hoop','6061 1 x 1/4 inch flat',2.70)
    soft('padtop_'+str(x),x-12,x+12,-84,84,388,392)
# End angles react into the deck through two bolts each. Carrier never projects from chassis.
for sign,n in ((-1,'aft'),(1,'fore')):
    x0=-117.175 if sign<0 else 195.175
    angles=lambda a,b: sorted((x0-sign*a,x0-sign*b))
    angle=box(*angles(0,25.4),-57,57,decktop,241.525).fuse(box(*angles(0,3.175),-57,57,decktop,263.75))
    for y in (-36,36):
        x=x0-sign*14
        angle=angle.cut(rod(x,y,237,2.75,7),cq.Solid.makeCone(2.75,5.25,2.5,(x,y,239.025)))
        deck=deck.cut(rod(x,y,231,2.75,9))
        add('endbolt_'+n+str(y),csk(x,y,241.525,5,16),'deck','M5 x 16 CSK',7.85)
        add('endnut_'+n+str(y),lock(x,y,227,5,5),'deck','M5 lock nut gauge',7.85)
    add('angle_'+n,angle,'deck','6061 1 x 1 x 1/8 angle envelope',2.70)
    soft('endliner_'+n,*angles(3.175,6.175),-57,57,242,263.75)
soft('mattress',-90,167,-85,85,decktop,244)
soft('tail_insulator',-111,-90,-56,56,241.525,244)
soft('nose_insulator',167,189,-56,56,241.525,244)
add('pan36',deck,'deck','6061 1/4 inch sheet',2.70)
add('N40',pack,'energy','ABL-048040P case reserve',kg=11.1)
# Separate reserved bundle in front of pack. No supplier lead coordinates.
add('N40_keepout',box(189,253,-57.5,57.5,268,368),'reserve','SB50 / PP45 cable keepout')
# New captive leaf with rounded hood over the terminal keepout. Reuse G35 metal side returns.
oldleaf=leaf['T8_L1_leaf']
hood=bump(203,265,-72,72,251,385,17)
hood=cq.Workplane(obj=hood).faces('>X').edges().fillet(9).val()
inner=bump(195,262.4,-69.4,69.4,253.6,382.4,14.4)
inner=cq.Workplane(obj=inner).faces('>X').edges().fillet(6.4).val()
cover=oldleaf.fuse(hood).cut(inner)
add('S36_apron',cover,'shell','PETG geometry proxy',1.27)
removed.add('T8_L1_leaf')
save('hardware',list(layers.values()))
swap('S36',removed,take)
save('sequence',ops)
bb={k:mm(q)for k,q in body.items()}
save('installed',[dict(index=j+1,id=k,source=origins[k],bounds=fmt(bb[k]))for j,k in enumerate(body)])
