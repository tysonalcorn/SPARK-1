"""EE53 alternative on the same body. Neither the independent L30 supply nor the EE53 redistribution is installed."""
from coexist import *
from contextlib import redirect_stdout
d=Path('../EE53/hardware/electrical/ee53')
def step(x):
 t=rows(d/'tables'/(x+'.csv'));q=cq.importers.importStep(str(d/(x+'.step'))).val().Solids()
 assert len(t)==len(q) and all(w.isValid() and abs(w.Volume()-float(s['volume']))<.02 for s,w in zip(t,q))
 return dict(zip((i['id']for i in t),q))
def build():
 with redirect_stdout(io.StringIO()):v=load()
 for n in ids(r/'L29/parts.csv')+['fixed_base','T8_U2_front_R','T8_U2_rear_R']+ids(d/'tables/retired.csv'):del v[n]
 v.update(parts('unit30'))
 for g in ['panels','hanger']:v.update({'H30_'+k:q for k,q in parts(g).items()})
 for n in ['modules','relief']:
  for k,q in zip(ids(e/'tables'/(n+'.csv')),cq.importers.importStep(str(e/(n+'.step'))).val().Solids(),strict=True):
   if (k.startswith('D') and n=='modules')or k=='U_aft_lid52':v[k]=q
 J=step('carriers')
 assert len(v)==2370 and len(J)==41 and set(v)&set(J)=={'bridge'}
 v['H30_bridge']=v.pop('bridge')
 v.update(J)
 return v,J
def check():
 v,J=build()
 b={k:box(q) for k,q in v.items()}
 ext={k:tuple(map(float,row['bounds'].split()))for row in rows(d/'tables'/'scene.csv')for k in [row['id']]}
 assert len(v)==2411 and set(ext)==set(b)-{'H30_bridge'}
 print('missing from EE53, preserved bounds in mm',tuple(round(i,4)for i in b['H30_bridge']))
 print('reservations, max bound error mm',len(v),round(max(abs(z-t)for k,a in b.items()if k in ext for z,t in zip(a,ext[k])),6))
 def hits(q,skip=()):
  a=box(q);pairs=[]
  for k,j in b.items():
   if k in skip or any(min(a[i+3],j[i+3])-max(a[i],j[i])<.00001 for i in range(3)):continue
   u=conflict(v[k],q)
   if u>.0001:pairs.append((k,round(u,4)))
  return sorted(pairs)
 cross=[(k,hits(t,[k]))for k,t in J.items()]
 print('carrier installed, hits',len(cross),[(k,h)for k,h in cross if h])
 Q=step('ports')
 skip={k for k in J if 'landing' in k}
 for dx in [0,-1,1,-1.7,1.7,-2,2]:
  sh=[(k,hits(t.translate((dx,0,0)),skip)) for k,t in Q.items() if '_arc' in k or k.endswith('1')]
  print('lead and arc rigid X shift mm, positive intersections mm3',dx,[(k,h)for k,h in sh if h])
 for k in ['D','U']:
  for x in [159.59,167.21]:
   for y in [-46.75,46.75]:
    print('straight driver',k,x,y,hits(cq.Solid.makeCylinder(2.5,106,(x,y,289.5 if k=='D' else 349.5)),skip))
 for k,q in step('displacement').items():
  print('alternative volume',k,hits(q))
 guard=step('displacement')['guard']
 for x in [0,-24,-48,-64,-80,-96]:
  print('deck further to rear, after both covers removed, mm',x,hits(guard.translate((x,0,0)),['tower_aft_lid','tower_fore_lid'])[:6])
if __name__=='__main__':check()
