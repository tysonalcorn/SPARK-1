"""L25 registration pads and detachable shoes in mm."""
from neck import *
def angle(i,j):return i//2*180+(1 if i%2==0 else -1)*(12 if j==0 else 34)+(180 if i%2 else 0)
def horiz(x,y,z,R,h,L,af,head):return cap(0,0,0,R,h,L,af,head).rotate((0,0,0),(0,1,0),90).translate((x,y,z))
z=923.65
def make():
 from preform import build
 G=build()[0];N={};H={};M=[]
 def add(k,q,mat,hand=False):
    assert len(q.Solids())==1 and q.isValid(),(k,len(q.Solids()))
    (H if hand else N)[k]=q.Solids()[0];c=q.Center()
    M.append(dict(id=k,material=mat,g=vol(q)*{'Al':.00270,'steel':.00785,'PETG':.00127,'foam':.000352*1.59/1.2}[mat],x=c.x,y=c.y,z=c.z,fixture=int(hand),release=0))
 for i in range(4):
    q=G['J24_door'+str(i)]
    F=r+6;R=F+1.20
    q=q.cut(rz(box(136,R,-14,14,918,929.1),at(i)))
    pad=box(F,R,-11.75,11.75,918.75,928.5)
    for j,v in enumerate((-6,6)):
        q=q.cut(rz(cx(136,151,v,923.8,3.60),at(i)),rz(cx(145.10,151,v,923.8,5.02),at(i)))
        pad=pad.cut(cx(136,151,v,923.8,3.95))
        spacer=cx(F,145.1,v,923.8,3.2).fuse(cx(145.1,146.1,v,923.8,4.6)).cut(cx(135,151,v,923.8,2.2))
        add('L%d_bushing%d'%(i,j),rz(spacer,at(i)),'steel')
        add('L%d_M4x16_%d'%(i,j),rz(horiz(146.1,v,923.8,2,4,16,3,3.55),at(i)),'steel')
    add('L%d_pad'%i,rz(pad,at(i)),'foam')
    for j in range(2):
        a=angle(i,j);tag='L%d_%d_'%(i,j)
        def rot(s):return rz(s,a)
        block=box(135,143,-17.5,17.5,z-4.85,z+4.85)
        q=q.fuse(rot(box(143,146.3,-17.5,17.5,z-5.1,z+5.1)))
        shoe=box(150,158,-10,10,z-4.8,z+25)
        for u in [-1,1]:
            y=u*13.6
            block=block.cut(cx(134,144,y,z,1.5))
            q=q.cut(rot(cx(142,151,y,z,1.94)),rot(cx(146.55,151,y,z,3.3)))
            add(tag+'seat'+str(u),rot(horiz(146.55,y,z,1.5,1.65,10,2,2.85)),'steel')
            d=4.85*u
            block=block.fuse(cx(142.9,150,d,z,3.9)).cut(cx(138,151,d,z,2))
            q=q.cut(rot(cx(142,151,d,z,4.38)))
            shoe=shoe.cut(cx(149,159,d,z,2.55),cx(149,159,d,z+19,2.7))
            add(tag+'service'+str(u),rot(horiz(158,d,z,2,4,16,3,3.55)),'steel',True)
        add(tag+'rail',rot(block.clean()),'Al')
        add(tag+'shoe',rot(shoe.clean()),'Al',True)
    add('L%d_panel'%i,q.clean(),'PETG')
 return N,H,M
if __name__=='__main__':
 N,H,M=make()
 for label,group in [('panels',N),('pickup',H)]:
    export(label,group);save_cad(label,group)
 save('panel-mass',M)
 print(len(N),len(H),[sum(r['g'] for r in M if r['fixture']==i)for i in range(2)])
