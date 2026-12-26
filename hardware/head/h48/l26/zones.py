from neck import *
V=unpack('S47');print(len(V))
a=[]
for k,q in V.items():
 x,y,z,X,Y,Z=bb(q)
 if x>150 or X< -150 or y>160 or Y< -160 or z>992 or Z<740:continue
 a.append(dict(k=k,x=x,y=y,z=z,X=X,Y=Y,Z=Z))
save('zones',a)
for k in ['crown','Y_plate']:
 q=V[k];print(k,brief(q))
 for face in q.Faces():
    if face.geomType()=='PLANE'and face.Area()>40:print(round(face.Area()),brief(face))
