from fit import *
p=Path('../S47-QA/studies/s47/results')
for n in ['loaded','signed']:
 Path('mass-'+n+'.csv').write_bytes((p/(n+'.csv')).read_bytes())
s=unpack('S47')
X=[]
for n in ['S47','S47-narrow']:
 z=(p/(n+'.zip')).read_bytes();print(n,sha(z));Path('f-'+n+'.zip').write_bytes(z)
 v=unpack('f-'+n)
 for k in sorted(set(s)|set(v)):
    if k in s and k in v:
        a,b=io.BytesIO(),io.BytesIO();s[k].exportBrep(a);v[k].exportBrep(b)
        if a.getvalue()==b.getvalue():continue
    X.append(dict(name=n,id=k,old=brief(s[k])if k in s else '',new=brief(v[k])if k in v else '',release=0))
 print(len(X))
if X:save('host-change',X)
