"""Study only. All apparatus and connectors are dimensional surrogates."""
from base import *
import itertools as it
from collections import Counter
v=scene('vehicle');assert len(v)==2138
cart={q['id']:v[q['id']] for q in rows('hardware_mass')if q['group']=='car' and q['id'].startswith('D_')}
strip=lambda k:k.startswith(('D_latch','D_toe','D_M4shell','D_aft_lid','D_fore_lid'))
hist=[];hit=[];cached={s:bb(s) for s in v.values()}
def test(k,aa,bb2):
 B={n:cached[t] if t in cached else bb(t) for n,t in bb2.items()};cnt=0;b=0;n=0
 for key,a in aa.items():
    p=bb(a)
    for name,t in bb2.items():
        if key==name:continue
        cnt+=1
        if not near(p,B[name]):continue
        b+=1;w=a.intersect(t).Volume()
        if w>.0001:hit.append(dict(case=k,moving=key,target=name,mm3=w));n+=1
 hist.append(dict(case=k,pairs=cnt,refined=b,hits=n))
def cyl(r,h,p,d=(0,0,1)):return cq.Solid.makeCylinder(r,h,p,d)
def compound(dic):return cq.Compound.makeCompound(list(dic.values()))
def dump(n,dic):
 cq.exporters.export(compound(dic),str(P/(n+'.step')))
 write(n,[dict(id=k,vol=t.Volume(),aabb=raw(bb(t))) for k,t in dic.items()])
# Controller audits. Include both harness approach sides in every check.
controller={k:t for k,t in v.items()if k in [s+str(i)+suffix for i in range(4)for s,suffix in [('cold',''),('iGVD',''),('J','1'),('J','-1')]]}
assert len(controller)==16
test('control_seated',controller,v)
for i in range(4):
 name='iGVD'+str(i);a=v[name];p=bb(a)
 around={k:t for k,t in v.items()if k not in [name,'J'+str(i)+'1','J'+str(i)+'-1']}
 for side in [-1,1]:
    for extra in [0,12,30,56]:
        y0=47.5;y1=91+extra;lo,hi=sorted([side*y0,side*y1])
        test('harness_'+str((i,side,extra)),{'end':box([p[0],lo,p[2],p[3],hi,p[5]])},around)
 for dz in [12,51,101,150]:
    test('lift_'+str((i,dz)),{name:a.translate((0,0,dz))},around)
for name in ['D_AM','D_DC24']:
 for dz in [0,5,25,51,101]:
    test('converter_lift_'+str((name,dz)),{name:v[name].translate((0,0,dz))},v)
# Face risk: 3 mm soft sleeve each side of 295 x 135 x 75, lateral registration in current car.
for side in 'DU':
 p=bb(v[side+'_B30']);b=[(p[i]+p[i+3])/2 for i in range(3)]
 for add in [0,1,2]:
    d=[295,75,135]if side=='D'else[295,135,75]
    t=box([b[i]+s*(d[i]/2+3+add)for s in (-1,1)for i in range(3)])
    test('padded_'+side+'_'+str(add),{'pad':t},{k:t for k,t in v.items()if k!=side+'_B30'})
# Bracket gauge. Retain 2 independent side fasteners. No rated material claims.
new={};other={};old={'D_tail','D_SB50','D_XT60','D_sled','D_B30'}
keep={k:t for k,t in v.items()if k not in old}
test('axial_legacy',{'SB50pair':box([152,201,249,193,282.3,276])},keep)
# Aligned on the long edge, with actual 3mm foam, constant floor pad and top compression allowance
padded=box([-166.5,179.5,220,134.5,260.5,361])
new['pack_in_foam']=padded
for q,t in list(keep.items()):
 if q.startswith(('D_strap','D_upperpad')):
    new[q]=keep.pop(q).cut(padded)
new['pack_side_half']=box([150,210,295,188,230,336])
other['load_side_half']=box([150,210,254,188,230,295])
# Approximate 16 mm round common protected pair. R20 centre-line. Demand factory drawing before release.
a=cq.Solid.makeTorus(20,8,(149,220,336),(0,1,0)).intersect(box([149,210,336,179,231,366]))
new['pack_tail']=a.fuse(cyl(8,14.5,(134.5,220,356),(1,0,0)))
b=cq.Solid.makeTorus(20,8,(169,200,254),(1,0,0)).intersect(box([159,200,224,179,230,254]))
other['load_tail']=b.fuse(cyl(8,44,(169,156,234),(0,1,0)))
new['charge_capped']=box([198,207,301,226,260,325])
a=cq.Solid.makeTorus(20,7,(212-20,207,313),(0,0,1)).intersect(box([192,177,303,223,207,323]))
new['charge_tail']=a.fuse(cyl(7,57.5,(134.5,187,313),(1,0,0)))
# U-channel, feet, split face and end lips, rear pillar at y=205. Bracket only intercepts the proposed boot.
rear=box([145,201,214,194,209,340]).fuse(box([145,209,250,149,232,340]),box([189,209,250,194,232,340]))
# clearance for rearward cable routed below connector
rear=rear.cut(box([158,200,224,180,210,248]))
plate=box([145,232,250,194,235,340])
for h in [250,336]:
    t=box([149,209,h,189,232,h+4]).cut(box([158,208,h-1,180,233,h+5]))
    plate=plate.fuse(t)
# Screw axes outside connector. Holes for retention pins only, thread engagement provisional.
for x,h in [(147,263),(191.5,328),(147,328),(191.5,263)]:
 s=cyl(1.5,12,(x,223,h),(0,1,0)).fuse(cyl(2.75,3,(x,235,h),(0,1,0)))
 new['M3_'+str(x)+'_'+str(h)]=s;rear=rear.cut(s);plate=plate.cut(s)
shoe=v['D_sled']
for x in [151,188]:
 s=cyl(1.5,11,(x,205,211)).fuse(cq.Solid.makeCone(3,1.5,1.5,(x,205,211)))
 new['foot'+str(x)]=s;rear=rear.cut(s);shoe=shoe.cut(s)
new.update(D_sled=shoe,backing=rear,retaining_fork=plate)
test('bracket_self',new|other,new|other)
test('bracket_full',new|other,keep)
dump('D49',new|other)
write('bracket_delta',[dict(id=k,kg=t.Volume()*1.4e-6 if k in ['retaining_fork','backing']else t.Volume()*7.85e-6)for k,t in new.items()if k.startswith(('foot','M3','retaining','backing'))])
for n,t in new.items():
 if n.startswith('M3'):
    a=bb(t);x=(a[0]+a[3])/2;h=(a[2]+a[5])/2
    test('driver_'+n,{'tool':cyl(3.25,130,(x,238,h),(0,1,0))},{k:t for k,t in (new|other|keep).items()if not strip(k)})
for j in [0,3,18,40,60,90]:
 test('lid_out_'+str(j),{'retaining_fork':plate.translate((0,j,0))},{k:t for k,t in (new|other|keep).items()if not strip(k)and not k.startswith('M3_')})
# Breaker/overvoltage reservations independent of the four-drive plinth. AABB only when screening cavities.
for h in [0,20]:
 test('sd1000_stack_'+str(h),{'reg':box([-135,159-h,478,160,286-h,519])},v)
write('partial',hist);write('partial_hit',hit)
print('before tilt',[(q['case'],q['hits'])for q in hist if q['hits']],flush=True)
# Retained OEM G48 carrier and drive guide. Test a +0.75mm lift rather than pivoting through the bed.
static={k:t for k,t in v.items()if not strip(k) and k not in cart and (cached[t][4]>165 and cached[t][2]<390)}
rcv=scene('loaded_D');rcv=dict(list(rcv.items())[:31]);bench={}
for k,t in rcv.items():
 if not k.startswith(('main','backup'))or 'post'in k:continue
 x=t.Center().x
 bench[k]=t.translate((((-25 if x>0 else 25)if k.startswith('main')else 0),-60,-.25 if k.startswith('main')else -.35))
for i,(a,b,A,B)in enumerate([(-194,-183,-194,-174),(246,257,237,257)]):
 bench['capt'+str(i)]=box([a,295,195,b,545,226]).fuse(box([A,295,219.75,B,545,226]))
# Vehicle male half and load lead must first demate, secure boots & park. Capture contingent on a verified mechanism.
car={k:t for k,t in cart.items()if k in keep}|new
for name,objects in [('stock',cart),('revised',car)]:
 for roll in [-.35,.35]:
    for lift in [.25,1.0]:
        for step in [0,12,45,85,110,160,200,240]:
            w={k:t.rotate((0,220,214),(1,220,214),roll).translate((0,step,lift))for k,t in objects.items()}
            test('transfer_'+str((name,roll,lift,step)),w,static|bench)
write('checks',hist);write('clashes',hit)
print('checks',len(hist),'hits',len(hit),'objects',len(new),len(keep),len(bench))
