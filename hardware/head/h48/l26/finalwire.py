"""Final-route fit versus the linked, rejected S47 assembly. No cable certification."""
from fit import *
D=unpack('reject26')
saved=cq.Shape.importBrep('feeds.brep')
shapes=dict(zip(Path('feeds.txt').read_text().splitlines(),saved.Solids(),strict=True))
A=[];secs={'Ethernet':cz(0,0,900,912,2.7),'tube_cut':band(5.1,6.5,900,912)}
for i,(x,y) in enumerate(station(3.4,10)):
 q=cz(x,y,900,912,.039*25.4/2);A.append(check('lead_'+str(i),q,secs));secs['wire_'+str(i)]=q
save_cad('section_leads',secs)
G={k:q for k,q in D.items() if overlap(bb(q),(-10,-195,863,10,195,1036))}
print('near',len(G))
for a in [0,180]:
 k='trunk_%d_4.25'%a
 A.append(check(k,shapes[k],G))
 for rise in [0,12,25,40,60]:
    k='terminal%d_pull%d'%(a,rise)
    q=rz(box(-8,8,66,124+rise,1015.7,1032.3),a)
    A.append(check(k,q,G))
save('lateral',A)
print(len(A))
