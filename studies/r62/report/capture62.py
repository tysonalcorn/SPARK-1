# SPDX-License-Identifier: MIT
"""Recheck C38 draw certificates, plate boundaries, stock identities and staged sequence."""
import math,csv,sys,collections
from pathlib import Path
l,s=map(Path,sys.argv[1:])
def rows(p):
 with p.open(encoding='utf8') as f:return list(csv.DictReader(f))
def val(r,k):return float(r[k])
series=collections.defaultdict(list)
for r in rows(l/'excursion38.csv'):
 assert r['drop']=='1.3'
 series[r['part'],r['bias']].append(r)
assert len(series)==12
mins=[]
for key,seq in series.items():
 pos=.1
 for t in seq:
  assert abs(val(t,'draw')-pos)<1e-7
  d=val(t,'min');nxt=val(t,'through')
  # For rigid translation, distance to a fixed obstacle can shrink
  # no faster than displacement. This applies to the sampled mesh pair set.
  assert d-(nxt-pos)>.0599999 and nxt>=pos
  mins.append(d-(nxt-pos));pos=nxt
 assert pos==335 and t['done']=='1'
print('C38: 12 mesh path chains from 0.1 to 335 mm at 1.3 drop, local lower bound %.5f mm'%min(mins))
d=rows(l/'delta38.csv');volume={r['part']:val(r,'new_mm3')for r in d}
slices=rows(l/'process38.csv')
shape=rows(l/'print38.csv')
assert len(shape)==len(slices)==len(d)==8
diff=[round(val(r,'cad')-volume[r['id']],4) for r in shape]
assert all(a['oriented']==a['watertight']=='1'for a in shape)
print('Pilot vs installed comparisons in mm3',diff)
for a in slices:
 e=min(val(a,'minX'),val(a,'minY'),256-val(a,'maxX'),256-val(a,'maxY'))-.35
 assert abs(e-val(a,'edge_less_035'))<1.e-5
def seconds(t):
 return sum(int(j[:-1])*{'h':3600,'m':60,'s':1}[j[-1]] for j in t.split())
t=sum(seconds(a['estimated']) for a in slices)
print('Generic slicer only 8 plates %.2f g, %d h %d min %d s, minimum XY allowance %.3f mm'%(sum(val(a,'g')for a in slices),t//3600,t//60%60,t%60,min(val(a,'edge_less_035') for a in slices)))
for phase in ('dock_guide_web','withdrawal','sleeve'):
 src=[r for r in rows(s/'sequence.csv') if r['phase']==phase]
 bad=[r for r in src if val(r,'pair_sum_mm3')>.0001]
 print(phase,len(src),'positions',len(bad),'blocked. Stations',sorted({r['station_mm']for r in bad}))
for t in ('front','rear'):
 r=next(q for q in rows(s/'panel.csv') if t in q['id'])
 print('S57',t,'skin mesh extents mm',*[round(val(r,k),2)for k in 'xyz'],'watertight-edge exceptions',r['non_two_edges'])

