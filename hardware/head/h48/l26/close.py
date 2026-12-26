"""S47 selected final host revisions and stationary tabletop inspection."""
from fit import *
D=unpack('base');R=unpack('link');F={k:q for k,q in D.items() if k.startswith('L')}; P=unpack('panels')|F
T=unpack('table');assert F.keys()<=T.keys()
save_cad('sleeves',F);export('table26',T|F);save_cad('facings',P)
audit=[]
for n in ['table','f-S47','f-S47-narrow']:
 V=T if n=='table' else unpack(n)
 assert F.keys()<=V.keys()
 print(n,len(V))
 for k,q in F.items():
    audit.append(dict(host=n,group='stationary',**check(k,q,V,[k])))
 if n=='table':continue
 H={k:q for k,q in V.items()if not remove(k) and k not in D}
 for k,q in (D|R).items():
    audit.append(dict(host=n,group='full',**check(k,q,H))); H[k]=q
 if n=='f-S47':
    export('stationary26',V|F);export('reject26',H)
 print(n,len(H))
 # check real clearance for early M4 and M5 bridge hardware and late seated socket shafts
 for k,q in R.items():
    if not k.startswith(('QS4_m4','QS4_m5')):continue
    x,y,z,X,Y,Z=bb(q);x=(x+X)/2;y=(y+Y)/2
    tool=cz(x,y,740,z+.01,3.1 if k.startswith('QS4_m4')else 3.85)
    for g,w in [('early',D|R),('late',H)]:
        audit.append(dict(host=n,group=g,**check(k+'driver',tool,w,[k])))
 save('closed',audit)
print('done')
