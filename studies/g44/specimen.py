# SPDX-License-Identifier: MIT
"""One unmachined S43 sample rail, short horizontal captive cell. No task torque or upper."""
from core import *
def pin(x,delta=0):
    c=complex(x,25)
    tip=cyl(c,22,3,11.25)
    shaft=cyl(c,-3,4,25)
    cap=cyl(c,-8.4,6.5,5.4)
    key=cq.Workplane("XZ",origin=(x,-8.6,25)).polygon(6,8/math.sqrt(3)).extrude(-3.4).val()
    return cap.cut(key).fuse(shaft,tip).clean().translate((0,delta,0))
def make():
    z=archive(content('panel43.zip'))
    rows=read(content('panel43.csv'))
    assert rows[0]['id']=='sample230'
    sample=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()[0]
    assert abs(sample.Volume()-37741.894)<.02
    # No drilled holes in sample. Flat bottom socket and axial entry over the mouth.
    block=box(-10,-2.70,-5,250,38.7,39)
    pocket=box(-1.25,-.85,0,232.5,21.7,37)
    # Corner clearances for 3 mm diameter mill. Round cutters centered on theoretical cavity corners.
    for x,y in product([-1.25,231.25],[-.85,20.85]):
        pocket=pocket.fuse(cq.Solid.makeCylinder(1.5,37,(x,y,0)))
    block=block.cut(pocket.clean())
    p={}
    for x in [40,85,145,190]:
        c=complex(x,25)
        block=block.cut(cyl(c,-5,4.4,27)).cut(cyl(c,22,3,15))
        p['pin'+str(x)]=pin(x)
    # 2 x fixture clearance passages for independent setup. Attachment and receiving bed unspecified.
    for x in [7,223]:
        for y in [29]:
            block=block.cut(cq.Solid.makeCylinder(3.4,42,(x,y,-6)))
    return dict(sample230=sample,receiver=block.clean())|p
def verify():
    parts=make()
    assembly('sample',parts)
    clear=[]
    for i,(key,q)in enumerate(parts.items()):
        for j,w in list(parts.items())[:i]:
            clear.append(dict(task='seated',first=key,second=j,mm3=intersect(q,w)))
    # Full shoulder and larger head path checked as two continuous cylinders plus a straight tool gauge
    for x in [40,85,145,190]:
        c=complex(x,25)
        p={'through':cyl(c,-60,4,82),'threads':cyl(c,-49,3,82.25),'head':cyl(c,-69,6.5,66),'bit':cyl(c,-123,3.5,114.6)}
        for k,g in p.items():
            for j,w in parts.items():
                if j=='pin'+str(x)or not bb(dims(g),dims(w)):continue
                clear.append(dict(task=k,first=x,second=j,mm3=intersect(g,w)))
    clear.append(dict(task='start_no_pins',first='worst_blank',second='receiver',mm3=intersect(box(-.25,-.1,0,230.5,20.2,72),parts['receiver'])))
    save('fixture_contacts',clear)
    print('conflicts',[r for r in clear if r['mm3']>1e-5])
    q=[]
    for mm,w,err,yaw,du,bias,bit in product([229.5,230.5],[19.8,20.2],[-.10,.10],[0,.15,.3,.5],[-.049,0],[-.25,.25],[-.1,.1]):
        length=232.5+err;slot=21.7+err
        tx=(length-mm*ph(yaw).real-w*ph(yaw).imag)/2-abs(bias)
        ty=(slot-w*ph(yaw).real-mm*ph(yaw).imag)/2-abs(bias)
        ht=25+bit-(8+du)/2-w
        tool=4.4+err/2-(8+du)/2-.15
        q.append(dict(length=mm,width=w,socket_error=err,yaw=yaw,pin_error=du,start_offset=bias,vertical_pin_error=bit,
            x_margin=tx,y_margin=ty,z_margin=ht,radial=tool,clears=int(min(tx,ty,ht,tool)>0)))
    save('fixture_fit',q)
    # Conservatively load one bar across the entire 25 mm span. Actual force-time history unknown.
    z=[]
    for loss,drop,stop in product(range(5),[0,.7,1.5],[.05,.25,1]):
        w=.2305*.5*9.80665
        av=w*(1+drop/stop)
        n=4-int(loss>0)
        F=3*av
        d=7.951
        z.append(dict(lost_station=loss,surviving=n,fall_mm=drop,arrest_mm=stop,weight=w,avg_N=av,one_pin_3x_N=F,
            bend_MPa=32*F*25/(4*math.pi*d**3),thread_cantilever_MPa=32*F*12.5/(math.pi*4.7**3),wall_MPa=F/(1.85*d),
            escape_left_mm=(40 if loss!=1 else 85),escape_right_mm=(40 if loss!=4 else 85)))
    save('fixture_load',z)
    for a in [0,.15,.3,.5]:print('yaw',a,sum(r['clears']for r in q if r['yaw']==a))
    print('stress',max(r['thread_cantilever_MPa']for r in z))
if __name__=='__main__':verify()
