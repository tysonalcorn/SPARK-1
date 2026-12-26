"""S39 parked volume witnesses for EE41, independent of the fixture assembly."""
from packet import *
from peers import group,cq,common,save,bounds
def et(k):return rows(arch['EE41'].read('hardware/electrical/ee41/'+k+'.csv'))
P=group([r['id']for r in rows(data('results/combined.csv','s39'))],data('results/parked.zip','s39'))
assert len(P)==2343
print('parked original N40',bounds(P['N40']))
out=[['study','strongest_reported_obstacle','rechecked_mm3','release']]
for r in et('fit/packs'):
 L,W,H=[float(r[k+'_mm']) for k in ('length','width','height')]
 envelope=cq.Solid.makeBox(L,W,H,(39-L/2,-W/2,244))
 pairs=[q for q in et('fit/pack_near') if q['case']==r['case']and float(q['overlap_mm3'])>1e-6]
 assert len(pairs)==int(r['conflicts'])
 if pairs:
  q=max(pairs,key=lambda v:float(v['overlap_mm3']))
  v=common(envelope,P[q['object']])
  assert abs(v-float(q['overlap_mm3']))<.01
  out.append([r['case'],q['object'],round(v,6),0])
  print('witness',out[-1])
 else:
  assert r['case']=='N40_flat_0'and max(abs(bounds(envelope)-bounds(P['N40'])))<.0001
save('pack-witnesses',out)
s=et('mission/sorties')
for r in s:
 ok=float(r['bus_min_V'])>=40 and float(r['drive_min_V'])>=40 and float(r['max_A'])<=18.8
 assert int(ok)==int(r['coincidence_screen'])==0
print('drive minimum supply stat for recorded 144 envelopes',max(float(r['drive_min_V'])for r in s),len(s),'fail')
