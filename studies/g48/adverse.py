# SPDX-License-Identifier: MIT
"""Cross-check installed solid extrema, rigid jaw displacement and cartridge lift sensitivity."""
from service import *
def audit():
    a=[];q=[];f=[];p=[];x0=[]
    models={'G48':bounds('vehicle'),'G47':{r['id']:list(map(float,r['bounds'].split()))for r in old('vehicle')}}
    for model,parts in models.items():
        for ang in [0,-5,5,-6,6,-10,10]:
            t=radians(ang)
            ext=[((x+13)*sin(t)+y*cos(t),i)for i,b in parts.items()for x,y in product(b[::3],b[1::3])]
            offset=13*sin(t)
            l,k=min(ext);h,j=max(ext)
            a.append(dict(model=model,yaw=ang,low=l-offset,high=h-offset,lowID=k,highID=j,
                room_each=(812.8-h+l)/2-25,origin=381.4-max(offset-l,h-offset),shift30=381.4-max(offset-l-30,h-offset+30),
                pivot=381.4-max(-l,h)))
    save('box_door',a)
    u=read_gauge('vehicle')
    for deg in [-3,-2,-1,-.5,0,.1,.2,.25,.35,.4,.5,.55,.6,.65,.7,.75,1,2]:
        for name in ['G46_lo','G46_hi']:
            v=u[name].rotate((-12.6,0,930),(-12.6,1,930),deg)
            for obj in ['S25_sleeve','S25_dummy','G44_USB_grip','U_roof','U_fore_lid']:
                y=u[obj]
                q.append(dict(deg=deg,jaw=name,target=obj,gap=v.distance(y),mm3=intersect(v,y)if bb(dims(v),dims(y))else 0))
    save('jaw',q)
    for side,s,d in [('D',1,60),('U',-1,0)]:
        fixed,draw,guides=bench(d)
        car={r['id']:flip(u[r['id']],s) for r in data('hardware_mass') if r['group']=='car' and r['id'].startswith(side+'_')}
        omit=tuple([side+'_'+x for x in ('latch','toe','M4shell','aft','fore')]+['tower_'])
        live={i:flip(t,s)for i,t in u.items()if i not in car and not i.startswith(omit) and
              max(s*j for j in models['G48'][i][1::3])>165 and models['G48'][i][5]>190 and models['G48'][i][2]<385}
        live.update(fixed|guides)
        ab={n:dims(t)for n,t in live.items()}
        pivot=250-d/2
        for deg,move,rise in product([-.35,.35],[0,160,240],[.25,.55]):
            lab=side+str(deg)+'_'+str(move)+'_'+str(rise)
            n=m=0;volume=0
            for key,v in car.items():
                b=v.rotate((0,pivot,214),(1,pivot,214),deg).translate((0,move,rise));B=dims(b)
                for name,t in live.items():
                    if not bb(B,ab[name]):continue
                    n+=1;vol=intersect(b,t)
                    if vol>1e-5:
                        volume+=vol;m+=1
                        p.append(dict(test=lab,part=key,neighbor=name,mm3=vol))
            f.append(dict(side=side,roll=deg,outward=move,lift=rise,pairs=n,hits=m,mm3=volume))
    save('tilt',f)
    if p:save('tilt_hits',p)
if __name__=='__main__':audit()
