"""Cross-study review of proposed interfaces only. Supply G41 results dir and L19 integrated.zip."""
from tower import *
g,l=map(Path,sys.argv[1:])
t=readin(D/'tower.csv',D/'tower.zip')
f=readin(g/'Cradle.csv',g/'Cradle.zip')
u=data(l,'assembly')
keys=zipfile.ZipFile(l).read('order.txt').decode().splitlines()
assert len(keys)==len(set(keys))==len(u)
s=old()
assert set(t)&set(f)=={'T_interface'}
print('shared',len(set(keys)&set(s)),len(f),len(u))
out=[]
for tag,p in [('S41',D/'tower.zip'),('G41',g/'Cradle.csv'),('G41',g/'Cradle.zip'),('L19',l)]:
    out.append(dict(source=tag,file=p.name,sha256=h(p),release=0))
save('peer-inputs',out)
tm={r['id']for r in read(D/'tower.csv')if r['group']=='bracket'}
assert len(tm)==140
ex=[];q={}
for k,v in zip(keys,u):
    if k in s:
        if abs(s[k].Volume()-v.Volume())>.001 or max(abs(bb(v)-bb(s[k])))>.005:
            ex.append(dict(id=k,original=s[k].Volume(),modified=v.Volume(),release=0))
    else:q[k]=v
if ex:save('peer-mods',ex)
print('changes',len(ex),'retired',set(s)-set(keys),'added',len(q))
p={k:v for k,v in t.items() if k!='T_interface'}
log=[]
for k,v in f.items():test(log,'G41 vs S41 excluding original table proxy',k,v,p)
for k,v in q.items():
    test(log,'L19 additional vs updated S41 bracket units',k,v,{m:p[m]for m in sorted(tm)})
    test(log,'L19 additional vs G41',k,v,f)
save('peer-cross',log)
for a in sorted(set(r['stage']for r in log)):
    print(a,{k:sum(r[k]for r in log if r['stage']==a)for k in ('candidates','narrow','hits')})

