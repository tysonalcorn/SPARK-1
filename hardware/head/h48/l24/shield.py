"""L24. Removable quadrants above the S45 ledges. All lengths mm."""
from neck import *
def build():
 N={};w={}
 def add(k,q,mat):
    assert q.isValid()and len(q.Solids())==1,k
    N[k]=q.Solids()[0]
    w[k]=dict(id=k,scope='common',material=mat,grams=round(vol(q)*{'Al':.0027,'steel':.00785,'PETG solid':.00127}[mat],6),bounds=brief(q),release=0)
 def shell(i,pts):
    return turn(pts+[(x-4,z) for x,z in pts[::-1]],i*90+.270,(i+1)*90-.270)
 for i in range(4):
    ang=at(i)
    foot=rz(shell(i,[(149.5,894),(149.5,916.95)]),-ang).fuse(box(r+6,146.5,-6,6,894,916.95))
    hood=rz(shell(i,[(149.5,918.25),(149.5,929),(124.5,954),(124.5,956),(137.2,968.7),(137.2,975.6)]),-ang).fuse(box(r+6,146.5,-12,12,918.25,929))
    anchor=box(r-6,r+6,-5.9,5.9,881,919).fuse(cz(r,0,877.7,881.1,6.35),box(r-6,r+6,-12,12,918.25,929)).clean()
    anchor=bore(anchor,r,0,876,894,2.5)
    for j,(y,z) in enumerate([(0,900),(0,911),(-6,923.8),(6,923.8)]):
        def slit(q):return q.cut(cx(138,153,y,z,2.45),cx(seat,153,y,z,4.25))
        if j<2:foot=slit(foot)
        else:hood=slit(hood)
        anchor=anchor.cut(cx(r-7,r+7,y,z,2))
        add('J24_M4_%d_%d'%(i,j),rz(screw(0,z),-at(0)).translate((0,y,0)).rotate((0,0,0),(0,0,1),ang),'steel')
    for n,q in [('plinth',foot),('door',hood),('boss',anchor)]:
        add('J24_'+n+str(i),rz(q.clean(),ang),'Al'if n=='boss'else'PETG solid')
 return N,w
if __name__=='__main__':
 G,W=build();save_cad('shield',G);export('shield',G);save('shield',list(W.values()))
 print('parts',len(G),'g',sum(x['grams'] for x in W.values()))
