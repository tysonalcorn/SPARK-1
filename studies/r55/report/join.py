"""R55 sensitivity only. Composite CAD is a comparison of occupied space."""
from mount import *
import math
E=Path('../EE52/hardware/electrical/ee52')
def T(name):return rows(E/'tables'/(name+'.csv'))
def roll(records):
 z=[math.fsum(float(t['kg'])*(float(t[k])if k else 1)for t in records)for k in ('','x','y','z')]
 return [z[0]]+[j/z[0]for j in z[1:]]
def mass():
 inc=rows(L/'increment.csv')
 assert len(inc)==109
 print('L29 replacement vector kg / centroid',roll(inc))
 print('rotary change from L28 locked',roll(inc)[0]-3.77577101)
 for choice in ['stationary','yaw comparison']:
  base=next(t for t in rows(G/'mass.csv') if t['branch']==choice and t['unit']=='5.0' and t['case']=='park_test')
  sums=[base]+[r for r in T('signed')if r['variant']=='future']
  print(choice,'EE52 future before head substitution',roll(sums))
  if choice=='stationary':
   print('G51 plus L29 no EE52',roll([base]+inc))
   print('G51 L29 EE52 future arithmetic only',roll(sums+inc))
  else:
   ref=next(r for r in T('mass') if r['variant']=='future' and r['unit']=='5.0' and r['case']=='park_test'and r['rear']=='swivel')
   assert max(abs(x-float(ref[k]))for x,k in zip(roll(sums),('kg','x','y','z')))<1e-5
 if (L/'ledger.csv').exists():
  a={r['id']:r for r in rows(L/'ledger.csv')}
  assert all(abs(float(r['kg'])+float(a[r['id']]['kg']))<1e-7 for r in inc if r['action']=='remove')
  print('S49F parked model and same ledger with change',roll(list(a.values())),roll(list(a.values())+inc))
 raw=rows(L/'regulated29.csv')
 for v in sorted(set(float(q['reference_V'])for q in raw)):
  lo=min(float(q['low'])for q in raw if float(q['reference_V'])==v)
  hi=max(float(q['high'])for q in raw if float(q['reference_V'])==v)
  print('Vref low high minimum W@4.5A',v,lo,hi,round(4.5*lo,4))
 print('minimum ref for 196.8 W low corner',196.8/4.5+2.872,'maximum ref for high',48-1.872)
 print('24 V at 9 A, adverse -1% set only',24*.99,24*.99*9)
def overlay():
 scene,_=load()
 removed={r['id']for f in ['retire','rack_retire'] for r in T(f)}
 assert len(removed)==29 and removed<=scene.keys()
 for k in removed:del scene[k]
 notes=[];cases={}
 for a in ['relief','modules','rack_trial']:
  for r,q in zip(T(a),cq.importers.importStep(str(E/(a+'.step'))).val().Solids(),strict=True):
   k=r['id'];v_error=q.Volume()-float(r['volume'])
   if abs(v_error)>.001: print('STEP discrepancy',k,round(v_error,6),round(1e6*v_error/q.Volume(),6),'ppm')
   assert q.isValid() and abs(v_error)<max(.001,1.e-5*q.Volume())
   if k in scene:notes.append(k)
   cases[a+'_'+k]=q
 print('would overwrite without namespacing',notes)
 print('counts retired retained added total',len(removed),len(scene),len(cases),len(cases)+len(scene))
 scene.update(cases)
 B={n:bb(t)for n,t in scene.items()}
 near_count=0;hits=[]
 for k,x in cases.items():
  for j,y in scene.items():
   if j in cases and j>=k or not near(B[k],B[j]):continue
   near_count+=1;v=common(x,y)
   if v>1e-4:hits.append((k,j,round(v,6)))
 print('new occupied-state pairs and positive volumes',near_count,hits)
 for j in ['U_aft_lid52','U_fore_lid52']:
  q=cases['relief_'+j]
  for off in [0,2,2.125,2.15,2.25]:
   R=q.translate((off,off,0));h=[]
   for k,x in cases.items():
    if k.endswith('spacer') and near(bb(R),B[k]):h.append((k,round(R.distance(x),5),round(common(R,x),5)))
   print(j,off,h)
 print('rail vs rail bounds',bb(scene['rail']),bb(cases['rack_trial_rail']))
if __name__=='__main__':mass();overlay()
