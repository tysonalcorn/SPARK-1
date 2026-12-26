# SPDX-License-Identifier: MIT
"""Rebuild the parked G50 comparison from the S49F functional groups.
Run from the R54 report directory. No fabrication or powered release.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import csv
import cadquery as cq
sys.path.insert(0,str(Path.cwd()))
from drive import rows, limits, overlap, dynamics

HERE=Path(__file__).resolve().parent
NATIVE=HERE.parents[1]/'native'

def records(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

def alternative():
    cache={}
    def solid(folder,row):
        path=folder/row['file']
        if path not in cache:
            cache[path]=cq.Shape.importBrep(str(path)).Solids()
        return cache[path][int(row['solid_index'])]
    native={r['id']:solid(NATIVE,r) for r in records(NATIVE/'order.csv')}
    assert len(native)==2208
    out=native.copy()
    for r in records(HERE/'delta.csv'):
        action,k,old=r['action'],r['id'],r['native_id']
        assert action in ('remove','replace','add','rename')
        if old:
            del out[old]
        if action!='remove':
            assert k not in out
            out[k]=native[old] if action=='rename' else solid(HERE,r)
    ids=[r['id'] for r in rows('alternate')]
    assert set(ids)==set(out) and len(ids)==len(out)==2335
    return {k:out[k] for k in ids}

def cad():
 cq.Shape._bool_op.__defaults__=(False,)
 D=alternative()
 print('alternate solids',len(D))
 for n,s in [('L',1),('R',-1)]:
  u='G'+n+'_'
  wheel,shim,ring,cap,shaft=[D[u+i] for i in ('ALEV','shim','ring','cap','shaft')]
  panel=D['W9_'+n+'_tail_door']
  ax=lambda t:sorted(x*s for x in limits(t)[1::3])
  pos=lambda t,d:t.translate((0,s*d,0))
  play=ax(ring)[0]-ax(shim)[1]
  fault=ax(cap)[0]-ax(shim)[1]
  print(u,'hub',ax(wheel),'ring',ax(ring),'end',ax(cap),'play',round(play,4),'ring lost',round(fault,4))
  for d in (0,play,fault-.01,fault,fault+.01):
   a=pos(wheel,d);b=pos(shim,d)
   print('outward, panel gap, ring hit, cap hit, journal hit',round(d,3),round(a.distance(panel),4),round(overlap(b,ring),4),round(overlap(b,cap),4),round(overlap(a,shaft),4))
  print('bore radial fit, wheel v shaft clash with 0.05 mm transverse offset',wheel.distance(shaft),round(overlap(wheel.translate((.05,0,0)),shaft),5))
  m=sum(.798 if k==u+'ALEV' else t.Volume()*{'steel':7.85,'PH':7.8,'Al':2.7}[next(w['mat']for w in rows('passive_mass')if w['id']==k)]*1e-6 for k,t in D.items()if k.startswith(u))
  print('module kg',m)

if __name__=="__main__":
    cad()
    dynamics()
