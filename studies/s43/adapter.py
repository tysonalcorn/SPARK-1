"""Stationary cross-study. The two alternative rails replace the collar yokes, without changing the parked links or projection."""
from vehicle import *
P=readorder(D/'replacement.zip')
C={r['id']:r['group']for r in read(D/'replacement.csv')}
foot={k:v for k,v in P.items()if k.startswith(('L20-yoke_','L20-strap_','L20-seat_'))}
neck={k:v for k,v in P.items()if '-U24_neck' in k}
old={k:v for k,v in neck.items() if '_M5x16_' not in k}
stay={k:v for k,v in P.items()if k.startswith('L20-stay')}
screws={k:v for k,v in neck.items()if k not in old}
assert len(foot)==14 and len(neck)==16 and len(stay)==8 and len(screws)==6
H={k:v for k,v in P.items()if k not in foot|old}
def axes(q):
    b=bb(q)
    return tuple(np.round((b[0:2]+b[3:5])*.5,5))
def rail(sign):
    a=box(44,-140,865,88.45,140,877.7)
    if sign<0:a=a.mirror('YZ')
    for key,v in screws.items():
        x,y=axes(v)
        if x*sign<0:continue
        a=a.cut(cyl(x,y,864,879,5.60)).cut(cyl(x,y,871.5,879,10.2))
    for j in (-1,1):a=a.cut(cyl(sign*76,j*111,864,879,5.7)).cut(cyl(sign*76,j*111,864,870.50,9.8))
    assert len(a.Solids())==1 and a.isValid()
    return a.Solids()[0]
rails={'S43-spine'+str(s):rail(s)for s in [-1,1]}
top={k:v for k,v in H.items()if k.startswith('L20-')}
low={k:v for k,v in H.items()if k not in top}
print('source',len(H),len(top),flush=True)
out=[]
j0={k:v for k,v in low.items()if k not in screws and bb(v)[5]>825 and C[k]!='08-shell'}
for k,v in rails.items():
    test(out,'seat',k,v,H)
    for d in [.05,2,7,12,25,75,200,420]:
        test(out,'plate down before skin '+str(d),k,v.translate((0,0,d)),j0)
    for d in [-.25,.25]:
        test(out,'X float '+str(d),k,v.translate((d,0,0)),H)
for k,q in screws.items():
    x,y=axes(q)
    for g in [5,15,35]:
        v=cyl(x,y,874.26 if g==5 else 884,1100,g)
        test(out,'first post driver '+str(g),k,v,j0|rails|stay)
        if g==5:test(out,'late post driver',k,v,H|rails)
    sweep=cyl(x,y,871.51,1040,9.2).fuse(cyl(x,y,855.5,875,5))
    test(out,'post screw in',k,sweep,j0|rails|stay)
for k,v in stay.items():
    if not k.startswith('L20-stay_M5'):continue
    x,y=axes(v)
    for r in [4.65,7.5]:
        c=cyl(x,y,640,865.49,r)
        test(out,'early stay tool '+str(r),k,c,rails|stay)
        test(out,'late stay tool '+str(r),k,c,H|rails)
    # Verify actual screw feed: a bolt that fits seated may not pass the bore.
    test(out,'head insertion from below',k,cyl(x,y,720,870.49,8.72).fuse(cyl(x,y,860,890.5,5)),rails|{n:w for n,w in stay.items()if n!=k})
    test(out,'wrong face above',k,cyl(x,y,890.51,1140,4.65),stay)
for k,v in stay.items():
    for d in [.05,1,25,150]:test(out,'stay down '+str(d),k,v.translate((0,0,d)),j0)
for k,v in top.items():
    if bb(v)[2]<922:test(out,'upper vs frame',k,v,low)
save('spine-check',out);counts(out)
p=low|rails|top
save('spine-index',[dict(id=k,group=C.get(k,'cross-study'),bounds=txt(bb(v)),mm3=round(v.Volume(),6),release=0)for k,v in p.items()])
save('change-map',[dict(id=k,action=s,group=C.get(k,'cross-study'),volume=round(v.Volume(),6),release=0)for s,q in [('retire L20',foot),('retire F3',old),('reuse F3',screws),('screen only',rails)]for k,v in q.items()])
writezip(rails|screws|stay,'neck-detail')
bundle(p,'coexistence')
print('readback',len(p),flush=True)
