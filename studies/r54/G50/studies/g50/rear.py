# SPDX-License-Identifier: MIT
from core import *
env=read_gauge("low")
aft=read_gauge("aft")
env={k:t for k,t in env.items() if k not in aft}
v={};m=[];rows=[];tooltests=[];p=math.pi
for sign,a,f in [(1,"LA_","GL_"),(-1,"RA_","GR_")]:
    X=-202
    def hit(k,t,mat="steel"):
        t=flip(t,sign)
        v[f+k]=t
        c=t.Center()
        kg=.798 if mat=='ALEV' else t.Volume()*dict(steel=7.85,Al=2.70,PH=7.8)[mat]*1e-6
        m.append(dict(id=f+k,mat=mat,kg=kg,x=c.x,y=c.y,z=c.z))
    plate=cub(X-52,X+52,172,184,14,124).cut(cy(X,171,70,12.1,16))
    flange=cy(X,184,70,38,10).fuse(cy(X,176,70,12,8),cy(X,194,70,13,2),cy(X,196,70,10,60.8),cy(X,256.8,70,9.5,1.3),cy(X,258.1,70,10,2.3)).cut(cy(X,242,70,3,22)).clean()
    internal={}
    for j in range(6):
        x=X+28*cos(j*p/3);h=70+28*sin(j*p/3)
        plate=plate.cut(cy(x,170,h,3.3,15))
        flange=flange.cut(cy(x,183,h,3,12))
        hit("fl"+str(j),bolt(x,-172,h,3,20,6,5,5).mirror('XZ'))
        internal[f+"fl"+str(j)]=flip(cy(x,56,h,3.1,110),sign)
    hit("shaft",flange,"PH")
    early={};later={}
    for j,(dx,h)in enumerate([(-43.5,23),(-40,115),(43.5,23),(40,115)]):
        x=X+dx
        k="st"+str(j)
        beam=cy(x,125.2,h,8,46.8).fuse(cy(x,122.2,h,5,3),cy(x,172,h,5,2)).clean()
        beam=beam.cut(cy(x,121,h,3,18),cy(x,158,h,3,17))
        for dx0 in [-9,7]:beam=beam.cut(cub(x+dx0,x+dx0+2,142,154,h-10,h+10))
        plate=plate.cut(cy(x,171,h,5.1,3.35),cy(x,171,h,3.3,15))
        for suffix in ['washer','root']:hit(k+suffix,flip(aft[a+k+suffix],sign))
        hit(k+"beam",beam,"Al")
        hit(k+"bolt",bolt(x,184,h,3,20,6,5,5))
        early[f+k+'root']=flip(cy(x,12,h,3.1,96),sign)
        later[f+k+'bolt']=flip(cy(x,190,h,3.1,115),sign)
    hit('plate',plate,'Al')
    compare(f+"flange_off_board",internal,v,tooltests)
    compare(f+"inside_before_deck",early,{k:t for k,t in (v|env).items()if 'wall' in k or 'st' in k},tooltests)
    compare(f+"inside_late",early,v|env,tooltests)
    compare(f+"face_before_rim_pods",later,v,tooltests)
    hit('ALEV',cy(X,206,70,70,40).fuse(cy(X,196,70,39,60)).cut(cy(X,195,70,10,62)).clean(),'ALEV')
    hit('shim',cy(X,256,70,13,.5).cut(cy(X,255,70,10.1,3)))
    hit('ring',cy(X,256.8,70,13,1.2).cut(cy(X,256,70,9.5,3)))
    hit('cap',cy(X,260.4,70,15,3).cut(cy(X,260,70,3.3,4)))
    hit('capbolt',bolt(X,263.4,70,3,16,3.3,5.25,4))
    compare(f+"cap_off_board", {f+'capbolt':flip(cy(X,266.7,70,3,100),sign)},v,tooltests)
    compare(f+"cap_late", {f+'capbolt':flip(cy(X,266.7,70,3,100),sign)},v|env,tooltests)
    compare(f+"face_late",later,v|env,tooltests)
    for name,shift in [('rim_insert',100),('rim_insert',10),('rim_insert',3),('rim_insert',0)]:
        j=f+'ALEV'
        compare(f+name+str(shift),{j:v[j].translate((0,shift*sign,0))},{k:t for k,t in v.items() if k not in [f+s for s in ['cap','capbolt','shim','ring']]},tooltests)
assembly('passive',v)
save('passive_mass',m)
compare('installed',v,env,rows,True)
save('rear_checks',rows);save('rear_tools',tooltests)
print('total',sum(r['kg']for r in m))

