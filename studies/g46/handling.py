# SPDX-License-Identifier: MIT
"""Four removable guards. Two captive metal nut plates per cover stay put while exchanging flush plugs for service tabs."""
from core import *
def spin(b,deg):return b.rotate((0,0,0),(0,0,1),deg)
def at(i):return degrees(atan2([111,111,-111,-111][i],[76,-76,-76,76][i]))
z=923.65
def panel(i,guard):
    # Workpiece datum is the lower land r149.5. Left and right quadrants are mirror datums.
    fixed={};op={};serv={};probe={}
    t=guard['J24_door'+str(i)]
    for j,a in enumerate([(i//2)*180+(1 if i%2==0 else -1)*b+(180 if i%2 else 0) for b in (24,74)]):
        def rot(p):return spin(p,a)
        tag='Q%d_%d_'%(i,j)
        nut=cub(138,143,-8,8,z-4.5,z+4.5)
        t=t.fuse(rot(cub(143,147,-8,8,z-5,z+5)))
        for y,r,R,H,N in [(-4,1.5,2.85,1.65,'lock'),(4,2,3.8,2.2,'blank')]:
            t=t.cut(rot(xc(142,y,z,r+.30,12)),rot(xc(147,y,z,R+.45,6)))
            nut=nut.cut(xc(137,y,z,r,7))
            screw=xc(139,y,z,r,8).fuse(xc(147,y,z,R,H))
            screw=screw.cut(xc(147+H*.55,y,z,r*.6,2))
            if N=='lock':fixed[tag+N]=rot(screw)
            else:
                op[tag+N]=rot(screw)
                # axial shoulder screw with drilled flat eye. Tool flats and thread retention remain open.
                hook=xc(139,y,z,2,8).fuse(xc(147,y,z,3.7,6)).fuse(cub(153,166,y-1.8,y+1.8,z-4,z+4)).cut(cy(160,y-3,z,2.1,6))
                serv[tag+'tab']=rot(hook)
                probe[tag+'rotate']=rot(xc(150,y,z,4.5,26).fuse(xc(139,y,z,2,11)))
        fixed[tag+'strip']=rot(nut)
    fixed['Q%d_shell'%i]=t.clean()
    for k,y in enumerate([-6,6]):
        probe['bit%d_%d'%(i,k)]=spin(xc(145.1,y,923.8,3.8,31).fuse(xc(176.1,y,923.8,3,138)).fuse(xc(314.1,y,923.8,12,75)),at(i))
    return fixed,op,serv,probe
def run():
    d=read_gauge('guard_zone');p={};ops={};sv={};tools={};rows=[];log=[];mm=[]
    others={k:r for k,r in d.items() if not k.startswith('J24_door')}
    for i in range(4):
        fixed,op,serv,probe=panel(i,d)
        p.update(fixed);ops.update(op);sv.update(serv);tools.update(probe)
        for k,b in (fixed|op|serv).items():
            density=1.27 if 'shell' in k else 7.85
            c=b.Center()
            mm.append(dict(id=k,g=b.Volume()*.001*density,x=c.x,y=c.y,z=c.z,fixture=int(k in serv)))
        t=d['J24_door'+str(i)];c=t.Center()
        mm.append(dict(id='remove'+str(i),g=-t.Volume()*.001*1.27,x=c.x,y=c.y,z=c.z,fixture=0))
    assembly('panel',p|ops);assembly('service',p|sv);assembly('guard_tool',tools,False)
    save('guard_mass',mm)
    compare('installed',p|ops,others,rows,True)
    compare('restrained',p|sv,others,rows,True)
    for i in range(4):
        body={k:v for k,v in (p|sv).items() if k.startswith('Q%d_'%i)}
        remain={k:b for k,b in (p|sv|others).items()if k not in body and k not in ['J24_M4_%d_2'%i,'J24_M4_%d_3'%i]}
        for k,b in tools.items():
            if not k.startswith(('Q%d_'%i,'bit%d_'%i)):continue
            test=remain|{n:v for n,v in body.items() if n!=k.replace('rotate','tab')}
            compare('tab' if k.endswith('rotate')else 'fastener',{k:b},test,rows)
        sign=[1,-1,-1,1][i]
        bounds={k:dims(b)for k,b in remain.items()}
        for x in [0,.1,1,3,6,10,18,30,50,80,120,160,210,270,330,390]:
            for dy,dz in ([(0,0),(0,-.45),(sign*.5,0)] if x in [0,3,18,80]else[(0,0)]):
                tests=0;hits=[]
                for k,v in body.items():
                    s=v.translate((sign*x,dy,dz));u=dims(s)
                    for j,g in bounds.items():
                        if bb(g,u):
                            tests+=1
                            n=intersect(s,remain[j])
                            if n>1e-5:hits.append('%s~%s %.4f'%(k,j,n))
                log.append(dict(q=i,x=x,dy=dy,dz=dz,tests=tests,n=len(hits),hits=' / '.join(hits)))
        save('sweep',log)
    save('guard_check',rows)
    print('sweep',sum(r['n']for r in log if r['dy']==r['dz']==0),sum(r['n']for r in log))
if __name__=='__main__':run()
