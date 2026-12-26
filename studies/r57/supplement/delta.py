"""Independent offline G53 / L31 late comparison. Python standard library, no hardware."""
from pathlib import Path
import zipfile,hashlib,io,csv,math,ast
from itertools import combinations
from math import sin,cos,radians,degrees,sqrt,hypot,pi
def file(s,h):
 a=next(Path('.').glob('*'+s+'*.zip'))
 assert hashlib.sha256(a.read_bytes()).hexdigest()==h
 z=zipfile.ZipFile(a); assert z.testzip()is None
 print(s,h,len(z.namelist()))
 return z
l=file('L31','ca497b92a3335fd977f1ca316ad908e1e41aca5355fd00c32462b3465b6d944c')
g=file('G53','a953832685b71537beb86188b86407ca31bc1d895b8ed8452838f7d31fcc6193')
def rows(z,n):return list(csv.DictReader(io.StringIO(z.read(('studies/g53/results/'if z is g else '')+n+'.csv').decode())))
def sel(t,**kw):return next(a for a in t if all(a[k]==str(v)for k,v in kw.items()))
print('G53 bridge incl C30 retirement, kg delta',sum(float(x['kg'])for x in rows(g,'parts')))
for e in ('armPair','wallR','armAll'):
 for extra in ('0','1'):
  r=[a for a in rows(g,'directions')if a['stage']=='E53' and a['gap']==extra and a['lost']==e]
  print('reported directional tests',e,extra,'misses',sum(int(a['misses'])for a in r),'of',sum(int(a['n'])for a in r))
for fault in ('armPair','wallR'):
 s=sel(rows(g,'joint'),fault=fault,stroke=2)
 E,Q=float(s['J']),float(s['studyN'])
 F=2*(E/.002+Q);y=F*1.5*118/44;P=21200
 assert abs(float(s['P'])-F)<.001
 print(fault,'2mm N, ratio, stroke at proof mm, min spacing at same 118mm lever mm',*[round(v,4)for v in (F,.55+y/P,1000*E/(.45*P*44/118/3-Q),F*1.5*118/(.45*P))])
# All nonnegative reaction extrema occur at vertices of the 4-reaction polytope.
def limits(r,s=0):
 m=sel(masses,case=r['case'],unit=r['unit'])
 x=float(m['x'])+float(r['dx'])+s*.07*float(m['z']);y=float(m['y'])+float(r['dy'])
 a,b=map(radians,[float(r['h1']),float(r['h2'])])
 p=[(176,236),(176,-236),(-202-29.36875*cos(a),197-29.36875*sin(a)),(-202-29.36875*cos(b),-197-29.36875*sin(b))]
 def det(a,b,c):return (a[0]-c[0])*(b[1]-c[1])-(b[0]-c[0])*(a[1]-c[1])
 q=[]
 for t in combinations(range(4),3):
  A,B,C=[p[k] for k in t];d=det(A,B,C)
  u,v=det((x,y),B,C)/d,det(A,(x,y),C)/d
  if min(u,v,1-u-v)>=-1e-8:
   R=[0]*4
   for i,n in zip(t,(u,v,1-u-v)):R[i]=max(n,0)
   q.append(R)
 return float(m['kg'])*9.80665,y,q
masses=[m for m in rows(g,'mass')if m['stage']=='E53'and m['choice']=='bridge']
z=38.1;left=sqrt(z*z-(31.75/2)**2)-6.35;k=sqrt(z*z-left*left)/left
out=[]
for r in rows(g,'edges'):
 if r['stage']!='E53' or r['d']!='31.75':continue
 W,y,q=limits(r)
 f=min(a+b for a,b,c,d in q)
 T=1.5*W*((1-f)*k+.07)
 assert abs(T/(W*f)-float(r['mu']))<1e-6 and abs(.070*T-float(r['rearOne']))<1e-5
 deficit=T-.60*f*W
 out.append([T/(W*f),.070*T,deficit,deficit*left*.001])
print('sill',len(out),'mu, front-only combined or one Nm, missing push N, equivalent extra trailing edge moment Nm',[(round(min(c),4),round(max(c),4)) for c in zip(*out)])
print('51 Nm exceeded by aggregate',sum(o[1]>51 for o in out),'required forward load fraction',round(1.5*(k+.07)/(.60+1.5*k),5))
st=[]
for r in rows(g,'stops'):
 if r['stage']!='E53':continue
 W,y,q=limits(r,int(r['sign']))
 nm=.07*W*(236+abs(y))/1000
 assert abs(nm-max(float(r['YL']),float(r['YR'])))<1e-6
 st.append((nm,min(min(a,b)for a,b,c,d in q)))
print('longitudinal one-side target maximum yaw Nm, zero possible normal on one front, tests',max(x[0] for x in st),sum(x[1]<1e-6 for x in st),len(st))
h={r['id']:float(r['kg'])for r in rows(l,'mass31')}
m=sum(float(r['g'])for r in rows(l,'parts31'))/1000
inc=m+(37**2-36**2)*pi/4*12*7.85e-6-h['retired parts30']
assert abs(inc-h['change incl bore'])<1e-8
print('L31 head kg, incremental kg',h['head L30 with bracket']+inc,inc)
print('Head increment only, before sub-gram skin difference G53 EE53 kg, S51 EE53 kg',99.45339901+inc,100.80935174455814+inc)
print('guides',len(rows(l,'guided31')),sum(int(x['blocks'])for x in rows(l,'guided31')),'at 4.58',sum(int(x['blocks'])for x in rows(l,'throw31')if ast.literal_eval(x['part'])[1]==4.58))
J=.040810971734664615;B=7.245;t=.035;T=5.766617837206121
for rpm in (0,1):
 w=rpm*pi/30
 def stop(t):
  d=w*t+T*t*t/(2*J)
  E=J*(w+t*T/J)**2/2
  return d+E/(B-T),B*E/(B-T),T+E/(radians(10)-d)
 lo,hi=0,.035
 for _ in range(60):
  mid=(lo+hi)/2
  if stop(mid)[0]>radians(10):hi=mid
  else:lo=mid
 a,work,torque=stop(t)
 print(rpm,'rpm, stop degrees, work J, max ms, min effective Nm at 35 ms',degrees(a),work,lo*1000,torque)
d=sel(rows(l,'demand31'),case='reserve')
# One missing corner (-a,-b) of the rectangular four-station pattern.
a=.0955*62/hypot(62,116);b=a*116/62
fa,mm=float(d['Fa']),float(d['M_Nm'])
def forces(j):
 x,y=mm*cos(radians(j))/a,mm*sin(radians(j))/b
 return [(fa-x)/2,(fa-y)/2,(x+y)/2]
Q=max(abs(f)for j in range(360)for f in forces(j))
print('one station absent lever estimate reaction N, linear peak at 1.3/0.5mm N',Q,2*Q*(1+.0013/.0005))
r=sel(rows(l,'currents31'),arch='cfb36_ratio',set_V='42.5',case='together',point='plus10')
P,V,R=map(float,[r['total'],r['source'],r['R']])
v=(V+sqrt(V*V-4*P*R))/2
assert abs(v-float(r['end_V']))<1e-6
print('concurrent pack W,V,A, watts excess, boundary source or max resistance needed',P,v,P/v,P-40*(V-40)/R,40+R*P/40,(V-40)*40/P)


