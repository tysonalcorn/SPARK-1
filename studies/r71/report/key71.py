# SPDX-License-Identifier: MIT
"""Read-only diagnostic for the G70 station. Requires CadQuery 2.7.0. No manufacturing instructions."""
from pathlib import Path
import csv,math,sys,itertools
import cadquery as cq
p=Path(sys.argv[1])
def entries(f):
 with (p/f).open(encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
def box(s):
 b=s.BoundingBox()
 return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def read(tag):
 parts=cq.importers.importStep(str(p/(tag+'.step'))).val()
 assert parts.isValid()
 solids=list(parts.Solids())
 out={}
 for r in entries(tag+'.csv'):
  b=list(map(float,r['extents'].split()))
  candidates=[s for s in solids if max(abs(x-y) for x,y in zip(b,box(s)))<.0001 and abs(s.Volume()-float(r['mm3']))<.0001]
  assert len(candidates)==1,(r['id'],len(candidates))
  out[r['id']]=candidates[0]
  solids.remove(candidates[0])
 assert not solids
 print(tag,len(out),'valid solids matched by dimensions and volume')
 return out
def volume(s,t):return sum(abs(a.Volume())for a in s.intersect(t).Solids())
def near(s,t):
 b,c=box(s),box(t)
 return all(min(b[i+3],c[i+3])-max(b[i],c[i])>1e-6 for i in range(3))
def check():
 parts=read('station')
 key,rim,shaft=[parts[n] for n in ('key','rim','shaft')]
 assert parts['field'].distance(parts['armature'])>.3499
 assert abs(key.Volume()-642.6)<1e-5
 for d in (0,.1,.5,1,2,4,8,12,16,17,18,19,20):
  t=(0,d,0)
  v=volume(key,rim.translate(t))
  w=volume(key.translate(t),shaft)
  print('outward %05.2f mm, key on shaft %9.5f mm3, key on rim %9.5f mm3'%(d,v,w))
  if d==0 or d>=19:assert v+w<1e-6
  if .1<=d<=16:assert v>1.6 and w>1.6
 d=0.1
 for axis in range(3):
  for s in (-d,d):
   k=key.translate(tuple(s if i==axis else 0 for i in range(3)))
   assert volume(k,rim)+volume(k,shaft)>1e-4
 print('All six independent 0.1 mm key translations obstructed in the seated stack')
 pairs={(n,m) for n,m in itertools.combinations(parts,2) if near(parts[n],parts[m])}
 listed={(r['name'],r['other']) for r in entries('contacts.csv') if r['category']=='internal_once'}
 print('Internal candidates',len(pairs),'listed',len(listed),'missing',len(pairs-listed))
 assert pairs==listed
 for n,m in pairs:assert volume(parts[n],parts[m])<1e-5,(n,m)
 print('All static internal overlaps below threshold. Seated geometry hides a blocked assembly path.')
if __name__=='__main__':check()
