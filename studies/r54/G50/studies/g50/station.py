# SPDX-License-Identifier: MIT
from core import *
def run():
    v=read_gauge("vehicle")
    B=bounds("vehicle")
    guards=read_gauge('ee_protected')
    allp={};records=[];tot=[];fin={};refs=[]
    for side,s,Y in [('D',1,268),('U',-1,328)]:
        p=side+'_'
        tr=lambda q:flip(q,s)
        near={k:tr(t) for k,t in v.items()if max(s*B[k][1],s*B[k][4])>=141 and B[k][2]<=398 and B[k][0]<280 and B[k][3]>-214 and not k.startswith((p+'aft_lid',p+'fore_lid',p+'M4shell',p+'gate',p+'fork',p+'load',p+'feed'))}
        for k,t in guards.items():
            if k.startswith(p):near[k]=tr(t)
        car={k:t for k,t in near.items()if k.startswith((p+'M3',p+'bridge',p+'strap',p+'pad',p+'upperpad',p+'lock',p+'fixed',p+'back',p+'guard',p+'source_tip',p+'mount',p+'out'))or k in ['U_pan','U_foam','U_XT60','U_chg_exit','D_sled','charge_tail','charge_capped','pack_in_foam']or k.startswith(('foot','U_foot'))}
        clips={k:t for k,t in near.items()if k.startswith((p+'latch',p+'toe'))}
        fix={k:t for k,t in near.items()if k not in car|clips}
        def ck(label,new,rest,x=0,y=0,z=0,internal=False):
            n=len(records)
            hits=compare(p+label,{k:t.translate((x,y,z))for k,t in new.items()},rest,records,internal)
            tot.append(dict(side=side,stage=label,n=len(new),x=x,y=y,z=z,pairs=len(records)-n,hits=len(hits),issue=" ".join(hits)))
        def part(prefix,key):return p+prefix+str(key)
        stand={};rails={};blades={};pins={};fixed={};posttools={}
        # 120 mm access from outside to each end of the carrier, plus full-length bore.
        for j,(x0,x1,x2,x3,xc)in enumerate([(-200,-183,-200,-174,-188.5),(246,263,237,263,251.5)]):
            web=cub(x0,x1,Y+52,Y+281,185,230)
            lip=cub(x2,x3,Y+52,Y+281,219.75,230)
            channel=web.fuse(lip).clean().cut(cy(xc,Y+43,216,5.1,250))
            # Outer ear to leave solid wall adjacent to the guide bore
            rails[part('mouth',j)]=channel
            for h in [56,241]:
                fixed[part('leg'+str(j)+'_',h)]=cub(x0,x1,Y+h,Y+h+24,0,185)
        for x in (-83,68):
            width=8 if x>0 else 11
            rail=cub(x-width,x+width,Y+15,Y+290,190.25,210.25)
            for u in [49,246]:fixed[part('rail_foot'+str(x)+'_',u)]=cub(x-width,x+width,Y+u,Y+u+24,0,190.25)
            for j,yy in enumerate((Y+250,172+240-10)):
                pin=zc(x,yy,194.25,4,30).fuse(zc(x,yy,224.25,6.5,8)).cut(cq.Workplane("XY",origin=(x,yy,228)).polygon(6,6/cos(math.pi/6)).extrude(6).val())
                pins[part("stop"+str(j)+"_bush_",x)]=zc(x,yy,210.25,6,14).cut(zc(x,yy,209,4.2,17))
                pinid=part("stop"+str(j)+"_",x)
                pins[pinid]=pin
                posttools[pinid]=zc(x,yy,232.25,3.6,200)
                rail=rail.cut(zc(x,yy,185,4,30))
                for k in fixed:
                    if bb(dims(fixed[k]),dims(pin)):fixed[k]=fixed[k].cut(zc(x,yy,184,4.5,32))
            rails[part("catch",x)]=rail
        # Ground boundary for checks only. Independence of anchors needs separate proof.
        for x in [-15,15]:
            blades[part('beam',x)]=cub(x-6,x+6,184,Y+280,197,210.5)
            # Lift together with beam. Second support beyond the stock rail inboard end.
            for yy in [279,Y+224]:
                stand[part('tower'+str(x)+'_',yy)]=cub(x-6,x+6,yy,yy+22,0,197)
        fixed.update(rails)
        outer={k:t for k,t in pins.items()if '_stop0_'in k}
        inner={k:t for k,t in pins.items()if '_stop1_'in k}
        first=fixed|blades|stand|outer
        ck("seated dock",first,fix|clips|car,internal=True)
        # Screws and driver access, including the four inboard toe screws.
        screws={k:t for k,t in clips.items()if '_M'in k}
        stops={k:t for k,t in clips.items()if '_M'not in k}
        check={k:cy((dims(t)[0]+dims(t)[3])/2,Y+10,(dims(t)[2]+dims(t)[5])/2,3.15,337)for k,t in screws.items()}
        ck("tools",check,fix|car|first|stops)
        for y in [1,12,23,40,70,132,224,307]:
            ck("screws",screws,fix|car|first|stops,y=y)
        for y in [1,4,9,15]:ck("stops",stops,fix|car|first,y=y)
        for x,j in [(-1,0),(1,1)]:
            t={p+'latch'+str(j):stops[p+'latch'+str(j)]}
            for n in [4,20,44,64]:ck("lateral",t,fix|car|first,x=n*x,y=15)
        for k,t in stops.items():
            if 'toe'in k:
                for n in [3,20,57,120]:ck("toe pull",{k:t},fix|car|first,y=15+n)
        for y in [98,45,12,2,0]:ck('blade entry',blades,fix|car|clips|fixed|outer,y=y)
        # Moving assembly on 0.55 mm lift, rail top 211.55.
        lift={k:t.translate((0,0,1.05))for k,t in (blades|stand).items()}
        ck('lifted',lift,fix|fixed|outer)
        for y in [0,3,12,24,40,51,69,96,126,156,184,208,228,240]:
            ck('draw',car,fix|fixed|lift|outer,y=y,z=.55)
        q={k:t.translate((0,240,.55)) for k,t in car.items()}
        ck('anti_return',inner,fix|fixed|lift|outer|q)
        ck('pin tool',posttools,fix|fixed|lift|pins|q)
        for y in [-7,7]:ck("arrest",q,pins,y=y)
        for d in [0,2,3,5]:
            ck('floor loss',q,rails,z=-d)
        ck("pin_mating",pins,fixed|lift,internal=True)
        allp.update({k:tr(t)for k,t in (fixed|lift|pins).items()})
        fin.update({k:tr(t)for k,t in q.items()})
        refs.extend([dict(side=side,id=k)for k in car])
    save('dock_contacts',records);save('dock_route',tot);save('contents',refs)
    assembly('station',allp);export('supported',allp|fin)
if __name__=="__main__":run()
