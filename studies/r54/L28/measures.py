from neck import *
def rows(n):return list(csv.DictReader(open(n+'.csv')))
def look(G):
 H=[]
 for k,q in G.items():
    l,m,n,x,y,z=bb(q)
    H.append(dict(id=k,box=brief(q),x=q.Center().x,y=q.Center().y,z=q.Center().z,V=vol(q)))
 save('centres',H)
 for k in ['crown','T_plate','T_cap','grid','spacer_0','foot_M4_0','upper_M4_0']:
    print(k)
    for face in G[k].Faces():
        if face.geomType()=='CYLINDER' and (face.Area()>5 or k=='crown') or face.geomType()=='PLANE'and face.Area()>100:
            print(face.geomType()[0],round(face.Area(),1),brief(face))
if __name__=='__main__':look(unpack('table26'))
