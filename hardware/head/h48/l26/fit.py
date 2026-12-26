from design import *
def check(k,q,V,skip=()):
 d=bb(q); n=0;hits=[]
 for name,p in V.items():
    if name in skip or not overlap(bb(p),d):continue
    n+=1;v=vol(p.intersect(q))
    if v>1.e-5:hits.append((name,round(v,6)))
 if hits:print(k,hits[:4])
 return dict(test=k,pool=len(V)-len(skip),near=n,count=len(hits),hits=str(hits),release=0)
if __name__=='__main__':
 V=unpack('S47');D=unpack('base')
 old={k for k in V if remove(k)};assert len(old)==44,len(old)
 T={k:q for k,q in V.items()if k not in old and k not in D}
 print(len(T),len(D))
 result=[]
 for k,q in D.items():
    result.append(check(k,q,T));T[k]=q
 save('fit-final',result);export('L26',T)
 print('retained',len(T))
