# SPDX-License-Identifier: MIT
"""Shoulder packaging hypothesis. A00 hole allocation, clocking, axial stack and shaft seat require supplier confirmation."""
from carrier import *
def shoulder():
    d=read_gauge('shoulder_zone')
    root='G28_R_'
    stripped={k:q for k,q in d.items() if not k.startswith(('G28_S_',root+'cup',root+'ring')) and k!='G28_U_channel'}
    x=-12.6;z=930
    def sector(y,h,R,r):return cy(x,y,z,R,h).cut(cy(x,y-.2,z,r,h+.4))
    # Three items may be assembled in this order: open socket with rear landing, gauged joint, separate closing face.
    socket=sector(-299,93.2,51,45.5).fuse(sector(-215.6,9.8,46,18))
    face=sector(-302,3,51,35.5)
    motor=sector(-311,12,35,9).fuse(sector(-299,82.4,45,9))
    link=d['G28_U_channel'].fuse(sector(-324.5,13.5,37.5,11))
    # eliminate old bolt holes in the disc, preserve the fork behind the disc
    link=link.fuse(sector(-324.5,13.5,32,11)).clean()
    for s,y in product([-1,1],[-28,20]):socket=socket.cut(cy(x+s*26,-213.3,z+y,1.5,9))
    q={};tooling={};traces=[]
    for tag,n,R,clock,a,l,engage,base in [('output',16,31,12,-321.5,16,6,-311),
                ('case',12,42,4,-302,10,10,-299),('retainer',12,48,19,-302,10,11,-299)]:
        for i in range(n):
            k='G46_'+tag+str(i)
            c=S+R*ph(clock+i*360/n)
            X,Z=c.real,c.imag
            def bore(y,v,r):return cy(X,y,Z,r,v-y)
            H,head,af=(3,2.75,2.5) if tag=='output'else(1.65,2.85,2)
            q[k]=bolt(X,-a,Z,1.5,l,H,head,af).mirror('XZ')
            if tag=='output':
                link=link.cut(bore(-347,a,3.12),bore(a-.2,-310,1.7));motor=motor.cut(bore(base-.1,base+engage,1.5))
            else:
                face=face.cut(bore(-307,-298,1.7))
                if tag=='case':motor=motor.cut(bore(base-.1,base+engage,1.5))
                else:socket=socket.cut(bore(base-.1,base+engage,1.5))
            tooling[k+'_tool']=bore(a-49,a-H,3.0).fuse(bore(a-124,a-49,2.4),bore(a-193,a-124,12))
            traces.append(dict(id=k,x=X,z=Z,top=a-H,under=a,length=l,engaged=a+l-base,bottom=base+engage-a-l))
    save('bolt90',traces)
    q.update(G46_face=face.clean(),G46_cup=socket.clean(),G46_HJ2_90=motor.clean(),G46_channel=link.clean())
    for k,t in q.items():assert len(t.Solids())==1,(k,len(t.Solids()))
    assembly('conversion',q)
    assembly('keys90',tooling,False)
    rows=[]
    compare('revised',q,stripped,rows,True)
    # Inboard fixed root to be supported in a bench nest. Closing ring before output link, covers last.
    fixed={k:b for k,b in stripped.items() if k.startswith('G28_R_web')}|q
    for tag in ['case','retainer','output']:
        refs={k:b for k,b in fixed.items() if (tag=='output' or k!='G46_channel' and not k.startswith('G46_output'))}
        tools={k:b for k,b in tooling.items()if k.startswith('G46_'+tag)}
        compare(tag,tools,refs,rows)
    save('fit90',rows)
    removed={k:t for k,t in d.items()if k not in stripped}
    masses=[]
    for sig,s in [(-1,removed),(1,q)]:
        for k,t in s.items():
            if k in ['G46_HJ2_90','G28_S_gauge']:kg=1.6 if sig==1 else 1.17
            else:
                aluminum=k in ['G46_face','G46_cup','G46_channel','G28_U_channel','G28_R_cup','G28_R_ring']
                kg=t.Volume()*(2.7e-6 if aluminum else 7.85e-6)
            c=t.Center()
            masses.append(dict(id=k,kg=kg*sig,x=c.x,y=c.y,z=c.z))
    save('mass90',masses)
    print('increment',sum(r['kg']for r in masses))
if __name__=='__main__':shoulder()
