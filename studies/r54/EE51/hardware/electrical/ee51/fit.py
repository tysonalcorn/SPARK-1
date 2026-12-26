"""Only inert gauges. No release. All dimensions mm."""
from base import *
from itertools import product
def cyl(r,h,p,d=(0,0,1)):return cq.Solid.makeCylinder(r,h,p,d)
old=step('interface')
new={k:v for k,v in old.items()if k.startswith(('D_strap','U_strap','D_upper','U_upper','foot','charge','pack_in','D_sled','U_foam','U_foot','U_pan','U_chg_exit'))}
rm={r['id']for r in rows('D49')+rows('U49')}|{'U_SB50','U_sled','U_tail'}
assert len(rm)==32
# Rotate housing about Z. Both wires turn in independent vertical planes.
for y in [212,228]:
 joint=cq.Solid.makeTorus(22,3.1,(147,y,346.3),(0,1,0)).intersect(box([147,y-5,346.3,176,y+5,375]))
 new['D_out'+str(y)]=joint.fuse(cyl(3.1,12.5,(134.5,y,368.3),(1,0,0)))
 joint=cq.Solid.makeTorus(20,3.1,(189,y,265),(0,1,0)).intersect(box([162,y-5,240,189,y+5,265]))
 new['D_feed'+str(y)]=joint.fuse(cyl(3.1,6,(189,y,245),(1,0,0)))
back=box([145,199,214,161.05,244,349]).fuse(box([161.05,199,214,193,207.5,225]))
back=back.cut(box([144,198,289,162,211,323]))
priorback=back
back=back.cut(box([158.05,198,228,162,245,297.5]))
for x in [151,188]:back=back.cut(cyl(1.5,9,(x,205,214)))
a=box([161.05,201.75,305.65,176.95,238.25,346.3])
for zc in [339.9,320.8]:
 sh=cyl(1.5,24,(152.95,220,zc),(1,0,0)).fuse(cyl(2.75,3,(176.95,220,zc),(1,0,0)))
 a=a.cut(cyl(1.85,18,(160,220,zc),(1,0,0)));back=back.cut(sh)
 new['D_mount'+str(zc)]=sh
new['D_fixed']=a;new['D_load']=box([161.05,201.75,265,176.95,238.25,305.65])
# Retainer has two lands under shoulders. Removable cross stop substitutes on the same two attachment stations.
# Side lips slide in Y along the cable keepout.
fork=box([145,244,250,182,250,274]).fuse(box([161.05,199,259,164.5,244,263.5]),box([175.2,199,259,182,244,263.5]))
shield=box([145,244,250,182,250,312]).fuse(box([161.05,196,291,182,244,295]),box([180,196,295,182,244,312]))
for zc in (255,269):
 sh=cyl(1.5,16,(151,234,zc),(0,1,0)).fuse(cyl(2.75,3,(151,250,zc),(0,1,0)))
 back=back.cut(sh)
 bore=cyl(1.75,8,(151,243,zc),(0,1,0))
 fork=fork.cut(bore);shield=shield.cut(bore);new['D_lock'+str(zc)]=sh
new['D_fork']=fork;new['D_back']=back
# U support and cables. Original mobile straight tail terminates at service interface.
ua=box([150.75,-268.65,254.55,187.25,-228,270.45])
ub=box([145,-310.55,246.55,193,-225,254.55]).fuse(box([145,-276,214,153,-225,246.55]),box([185,-276,214,193,-225,246.55]))
for yy in [-234.4,-253.5]:
 sh=old['U_mount'+str(yy)]
 ua=ua.cut(cyl(1.85,18,(169,yy,254)));ub=ub.cut(sh);new['U_mount'+str(yy)]=sh
for x,yy in product([149,189],[-232,-268]):ub=ub.cut(new['U_foot'+str(x)+'_'+str(yy)])
gate=box([145,-317,246.55,193,-310.55,273]).cut(box([154,-318,254.55,184,-310,274]))
ush=box([145,-317,246.55,193,-310.55,276]).fuse(box([145,-310.55,254.55,193,-279,276]))
ush=ush.cut(box([148,-311,254,190,-283,277]))
for x in [149,189]:
 sh=old['U_lock'+str(x)]
 bore=cyl(1.7,8,(x,-318,250.55),(0,1,0))
 gate=gate.cut(bore);ush=ush.cut(bore);ub=ub.cut(sh);new['U_lock'+str(x)]=sh
new['U_gate']=gate;new['U_fixed']=ua;new['U_back']=ub
new['U_load']=box([150.75,-309.3,254.55,187.25,-268.65,270.45])
for x in [161,177]:
 for f in ['feed','out']:new['U_'+f+str(x)]=old['U_'+f+str(x)]
guards={'D_guard':shield,'U_guard':ush}
for side in 'DU':
 a=[161.05,201.75,298.3,176.95,238.25,305.65]if side=='D'else[150.75,-276,254.55,187.25,-268.65,270.45]
 guards[side+'_source_tip']=box(a)
save('installed',new);save('protected',guards)
# Each service state includes the remainder of the correct full vehicle.
hit=[];stats=[];models=[]
def check(case,aa,ob,internal=False):
 b=c=0
 for k,t in aa.items():
    p=bb(t)
    for l,s in ob.items():
        if internal and l<=k:continue
        if not near(p,B[l]):continue
        b+=1;w=sum(abs(o.Volume())for o in t.intersect(s).Solids())
        if w>.0001:
            c+=1;hit.append(dict(model=model,check=case,item=k,other=l,overlap=w))
 stats.append(dict(model=model,check=case,n=len(aa),pool=len(ob),candidates=b,clashes=c))
for model in ['Sbody','overlay']:
 v=scene(model);B=edges(model)
 if model=='overlay':rm=(old.keys()-{'U_pan'})|{'U_sled'}
 assert rm<=v.keys(),rm-v.keys()
 obs={k:s for k,s in v.items()if k not in rm}
 if model=='overlay':
    new['D_sled']=v['D_sled'];new['U_pan']=v['U_sled']
 B.update({k:bb(t)for k,t in (new|guards).items()})
 for k,t in new.items():models.append(dict(model=model,key=k,V=t.Volume(),x=t.Center().x,y=t.Center().y,z=t.Center().z))
 check('installed',new,obs);check('internal',new,new,True)
 openbody={k:t for k,t in obs.items()if not k[2:].startswith(('aft_lid','fore_lid','M4shell'))}
 for side in 'DU':
    d=side=='D'
    locks={k:t for k,t in new.items()if k.startswith(side+'_lock')}
    for k,t in locks.items():
        x,y,z0=bb(t)[:3]
        tool=cyl(3.5,140,(x+2.75,253,z0+2.75),(0,1,0))if d else cyl(3.5,140,(x+2.75,-460,z0+2.75),(0,1,0))
        check(k+' driver',{'tool':tool},openbody|new)
    fixed=openbody|{k:t for k,t in new.items() if not k.startswith(tuple(side+'_'+q for q in ['load','feed','lock','fork','gate']))}
    load={k:t for k,t in new.items()if k.startswith((side+'_load',side+'_feed'))}
    gate={k:t for k,t in new.items()if k.startswith((side+'_fork',side+'_gate'))}
    g={side+'_guard':guards[side+'_guard']};tip={side+'_source_tip':guards[side+'_source_tip']}
    parking=fixed|tip|g|locks
    for k,t in locks.items():
        x,y,z0=bb(t)[:3]
        tool=cyl(3.5,140,(x+2.75,253,z0+2.75),(0,1,0))if d else cyl(3.5,140,(x+2.75,-460,z0+2.75),(0,1,0))
        check(k+' protected_driver',{'tool':tool},parking)
    check(side+' protected',g|tip|locks,fixed); check(side+' protected internal',g|tip|locks,g|tip|locks,True)
    for n in [0,2,6,12,24,36,48,64,88,110,144]:
        delta=(0,n if d else -n,0)
        check(side+' remove_gate '+str(n),{k:t.translate(delta)for k,t in gate.items()},fixed|load)
        check(side+' cover '+str(n),{k:t.translate(delta)for k,t in g.items()},fixed|tip)
        check(side+' depart '+str(n),{k:t.translate((0,n,-24)if d else(0,-24-n,0)) for k,t in load.items()},fixed|tip)
    for q in (0,8,16,20,24,26,28):
        delta=(0,0,-q)if d else(0,-q,0)
        group={k:t.translate(delta)for k,t in load.items()}
        if q>=16:
            group['moving_nose']=box([161.05,201.75,305.65-q,176.95,238.25,313-q]if d else[150.75,-268.65-q,254.55,187.25,-261.3-q,270.45])
        check(side+' travel '+str(q),group,fixed|(tip if q>=16 else {}))
    for n in [0,1,2,-2,-3,-4]:
        for dist in [0,24]:
            delta=(n,0,-dist)if d else(n,-dist,0)
            check(side+' lateral '+str(n)+' stroke '+str(dist),{k:t.translate(delta)for k,t in load.items()},fixed)
    if d:
        for n in [-2,2]:
            for dist in [0,24]:
                delta=(n,0,-dist)
                check('legacy unrelieved '+str(n)+' stroke '+str(dist),{k:t.translate(delta)for k,t in load.items()},{'D_back':priorback})
        # Controlled removal from the service end after opening the gate. Include full load nose throughout exit.
        for shift in [0,6,18,35,60,90,150]:
            check('moving tip '+str(shift),{'tip':box([161.05,201.75+shift,281.65,176.95,238.25+shift,289])},fixed|tip)
            check('U moving tip '+str(shift),{'tip':box([150.75,-292.65-shift,254.55,187.25,-285.3-shift,270.45])},
              openbody|{k:t for k,t in new.items()if not k.startswith(('U_load','U_feed','U_lock','U_gate'))}|{'U_source_tip':guards['U_source_tip']})
    # Variations increase the cable and housing keepout, including 0.5 mm broader tolerance per face.
    if d:
        for b in [0.5,1,2]:
            f={k:v for k,v in (new|obs).items() if not k.startswith(('D_feed','D_out','D_load','D_fixed'))}
            checks={}
            for y in [212,228]:
                r=3.1+b
                checks['load'+str(y)]=cq.Solid.makeTorus(20,r,(189,y,265),(0,1,0)).intersect(box([162,y-6,238,189,y+6,265])).fuse(cyl(r,6,(189,y,245),(1,0,0)))
                checks['tail'+str(y)]=cq.Solid.makeTorus(22,r,(147,y,346.3),(0,1,0)).intersect(box([147,y-6,346.3,176,y+6,375])).fuse(cyl(r,12.5,(134.5,y,368.3),(1,0,0)))
            check('seated growth '+str(b),checks,f)
            check('24 growth '+str(b),{k:t.translate((0,0,-24))for k,t in checks.items() if k.startswith('load')},fixed)
    # Installed boot envelope, not the housing length plus another 51.6.
    cap=box([155.05,196.75,294.7,182.95,243.25,346.3]if d else[145.75,-279.6,248.55,192.25,-228,276.45])
    check(side+' 134G1 outside',{'boot':cap},{k:v for k,v in fixed.items()if not k.startswith((side+'_fixed',side+'_mount',side+'_out'))})
 write('collision',hit or [dict(model='none',check='',item='',other='',overlap=0)])
 write('checks',stats);write('pieces',models);write('host_subtractions',[dict(host=model,id=k)for k in sorted(rm)]+([] if model=='Sbody'else previous))
 if model=='Sbody':previous=[dict(host=model,id=k)for k in sorted(rm)]
 print(model,len(hit),flush=True)
