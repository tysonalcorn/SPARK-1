"""Flange and torsion tube reserves. No torque credited. Original simplified hardware."""
from fit import *
a=unpack('base');N={}
Y=a['drilled_plate'];t=box(-18,18,-56,56,850.8,855.8).fuse(cz(0,0,850.8,855.8,24))
t=bore(t,0,0,849,857,12.5)
for i,(u,v)in enumerate(product([-1,1],repeat=2)):
 x,y=u*13,v*51
 t=t.fuse(cz(x,y,855.8,865,4.75));t=bore(t,x,y,850,866,2.3)
 Y=bore(Y,x,y,864,874,2)
 N['QS4_m4_'+str(i)]=cap(x,-y,-850.8,2,4,20,3,3.55).rotate((0,0,0),(1,0,0),180)
for i,(x,y)in enumerate(station(17.5,3)):
 t=bore(t,x,y,850,856,2.7)
 N['QS4_m5_'+str(i)]=cap(x,-y,-848.5,2.5,5,16,4,4.25).rotate((0,0,0),(1,0,0),180)
 N['QS4_lock_'+str(i)]=bore(hexagon(x,y,855.8,5.2,8),x,y,855,862,2.5)
N['QS4_beam']=t.clean()
N['QS4_Body']=cz(0,0,812.4,856,11).fuse(cz(0,0,856,864.2,4.95),drill(cz(0,0,848.5,850.8,22),17.5,848,851,2.7,3)).clean()
N['QS4_sleeve']=ring(5.1,6.5,856.8,977)
N['drilled_plate']=Y
assert all(q.isValid() and len(q.Solids())==1 for q in N.values())
export('link',N);save_cad('link',N)
m=[];A=[]
for k,q in N.items():
 c=q.Center();den=.0027 if k in ('QS4_sleeve','QS4_beam','drilled_plate')else .00785
 m.append(dict(part=k,g=vol(q)*den if k!='QS4_Body' else 'within existing allowance',x=c.x,y=c.y,z=c.z,release=0))
save('link-mass',m)
V=unpack('S47');H={k:q for k,q in V.items()if not remove(k)}|a
zones={r['k']:list(map(float,(r[x]for x in ('x','y','z','X','Y','Z'))))for r in rows('zones')}
Z={k:q for k,q in H.items()if k!='drilled_plate' and (k in a or k in zones and overlap(zones[k],(-38,-60,800,38,60,980)))}
print('testing',len(Z))
for k,q in N.items():
 A.append(check(k,q,Z));Z[k]=q
save('link-fit',A)
# Sample plug volumes near actual controller shelf and both chokes. Point inclusion is independent of Booleans.
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
J={k:v for k,v in V.items()if k.startswith('H9_CP_')and overlap(bb(v),(-125,-125,976,125,125,1034))}
C={k:BRepClass3d_SolidClassifier(q.wrapped) for k,q in J.items()}
def hit(p):
 x,y,z=p;rc=[]
 for k,w in C.items():
    l,m,n,s,t,u=bb(J[k])
    if l<x<s and m<y<t and n<z<u:
        w.Perform(gp_Pnt(float(x),float(y),float(z)),.000001)
        if w.State()==TopAbs_IN:rc.append(k)
 return rc
W=[]
for h in [0,90,180,270]:
 theta=math.radians(h);f=math.cos(theta);g=math.sin(theta)
 for R in (4.25,5.25,6.5):
    count=0;hits={};M=[]
    for b in np.linspace(0,math.pi/2,49):
        for phi in np.arange(16)*math.pi/8:
            x=R*.98*math.sin(phi);y=47-(47+R*.98*math.cos(phi))*math.cos(b);z=977+(47+R*.98*math.cos(phi))*math.sin(b)
            p=(x*f-y*g,y*f+x*g,z);count+=1
            for name in hit(p):
                hits[name]=hits.get(name,0)+1
                if len(M)<1:M.append(str([round(i,3)for i in p]))
    print(h,R,len(hits))
    W.append(dict(angle=h,radius=R,points=count,inside=sum(hits.values()),solid_ids=str(hits),first=str(M),release=0))
save('points',W)
