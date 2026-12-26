"""Independent G41 export, S41 host, L19 alternate and gauge checks."""
from packet import *
from peers import *
from functools import lru_cache
from tempfile import TemporaryDirectory
def export(name):
 b=g('results/'+name+'.zip')
 info=gt(name)
 item=group([x['id'] for x in info],b)
 with TemporaryDirectory() as scratch:
  f=Path(scratch)/'screen.step'
  f.write_bytes(zread(b).read('assembly.step'))
  solids=cq.importers.importStep(str(f)).solids().vals()
  assert len(solids)==len(item)
  err=max(abs(s.Volume()-float(r['volume'])) for s,r in zip(solids,info))
  gap=max(max(abs(bounds(s)-bounds(base)))for s,base in zip(solids,item.values()))
  print('STEP-BREP',name,len(solids),'max delta volume and box',err,gap,flush=True)
  assert err<.01 and gap<.003
 return item
cr=export('Cradle')
fo=export('Footing')
for n in ('CenterSpace','Aperture'):export(n)
T=group([r['id']for r in tr('tower')],data('results/tower.zip'))
E=T|cr
assert len(E)==443
L=l('G41-trial.zip')
Q=group(zread(L).read('order.txt').decode().splitlines(),L)
assert len(Q)==1137 and E.keys()<=Q.keys()
assert max(abs(Q[k].Volume()-v.Volume())for k,v in E.items())<.01
assert max(max(abs(bounds(Q[k])-bounds(v)))for k,v in E.items())<.003
extra={n:v for n,v in Q.items()if n not in E}
full={n:v for n,v in E.items()if not n.startswith('land')}|fo
B={id(v):bounds(v)for v in [*full.values(),*E.values(),*extra.values()]}
def sel(d,*pref):return {k:v for k,v in d.items()if k.startswith(pref)}
def less(d,*remove):return {k:v for k,v in d.items()if not any(k in l for l in remove)}
def shift(d,a):return {k:v.translate(a)for k,v in d.items()}
def sweeps(d,f,t):
 out={}
 for k,v in d.items():
  bb=bounds(v)
  bottom=bb[:3]+np.minimum(f,t);sizes=bb[3:]+np.maximum(f,t)-bottom
  out[k]=cq.Solid.makeBox(*sizes,tuple(bottom))
 return out
out=[]
def tests(group,stage,items,ref,negative=False):
 for n,v in items.items():
  b=bounds(v)
  pairs={}
  for key,w in ref.items():
   if key==n:continue
   h=B[id(w)]
   if min(np.minimum(b[3:],h[3:])-np.maximum(b[:3],h[:3]))<=1e-5:continue
   vv=common(v,w)
   if vv>1e-5:pairs[key]=vv
  out.append([group,stage,n,int(negative),' '.join(pairs),round(sum(pairs.values()),5),0])
seq='staged'
base='footing'
zero=(0,0,0)
bars=sel(cr,'under')
tie=sel(cr,'Ytie')
stops=sel(cr,'yblock')
fast=sel(cr,'Ybar','Ystop')
above=sel(cr,'upper','end','jaw')
tops=sel(cr,'top','cap')
low=bars|tie|stops|fast
ground=less(E,low,above,tops)
tests(seq,'bar forward',sweeps(bars,(520,0,.6),(0,0,.6)),ground)
tests(seq,'bar seat',sweeps(bars,(0,0,.6),zero),ground)
tests(seq,'tie side',sweeps(tie,(0,350,-.6),(0,0,-.6)),ground|bars)
tests(seq,'tie seat',sweeps(tie,(0,0,-.6),zero),ground|bars)
for j in [-1,1]:
 stop=sel(stops,'yblock'+str(j))
 tests(seq,'stop side',sweeps(stop,(0,j*180,.6),(0,0,.6)),ground|bars|tie)
 tests(seq,'stop seat',sweeps(stop,(0,0,.6),zero),ground|bars|tie)
def driver(q):
 b=bounds(q)
 return cyl(*(b[:2]+b[3:5])*.5,b[2]-98,b[2],9)
tools={k+' driver':driver(v)for k,v in fast.items()}
tests(seq,'driver',tools,ground|low)
for step in (0,1,10,15,20,25,30,40,55):
 tests(seq,'bolt and driver '+str(step),shift(fast|tools,(0,0,-step)),ground|bars|tie|stops)
tests(seq,'caps seat',sweeps(above,(0,0,150),zero),ground|low)
for offset in (0,1,10,20,40,60,90):
 tests(seq,'cap '+str(offset),shift(tops,(0,0,offset)),less(E,tops))
print('stages',len(out),'conflicts',sum(bool(r[4])for r in out),flush=True)
assert len(full)==495
tests(base,'seat',fo,full)
inst={}
for i,j,c in product([-1,1],[-1,0,1],[225,263]):
 x,y=i*c,j*127
 site=f'F{i}_{j}_{c}_'
 env=less(full,sel(fo,site))
 inst[site+'low']=cyl(x,y,5,147.9,28).cut(cyl(x,y,112,148,21))
 inst[site+'high']=cyl(x,y,177.3,300,28).cut(cyl(x,y,177,210,21))
 tests(base,'withdraw bolt',{site:cyl(x,y,175.3,247,21)},env)
 tests(base,'withdraw nut',{site:cyl(x,y,0,149.9,21)},env)
 tests('controls','blind',{site:cyl(x,y,5,136.4,28)},full,True)
tests(base,'M10 sockets',inst,full)
tests(base,'M6 low',{k+' driver':driver(v)for k,v in sel(cr,'base').items()},full)
tests(base,'other L19 vs footing',fo,extra)
tests(base,'L19 vs socket',inst,extra)
save('G41-replay',[['group','stage','id','negative_control','hits','mm3','release']]+out)
counts=Counter((v[0],bool(v[4]))for v in out)
print('S41 with G41',len(E),'footing replaces 4 with',len(fo),'total',len(full),'L19 trial',len(Q),'extra',len(extra),counts)
assert counts=={('staged',False):340,('footing',False):200,('controls',True):12}
