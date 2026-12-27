# SPDX-License-Identifier: MIT
"""T4 touchdown. Test if any remaining stroke could simultaneously meet two label comparisons."""
from pathlib import Path
import sys,csv
G=Path(sys.argv[1])
def table(n):
 with (G/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def keys(r):return tuple(r[k]for k in ('case','cfg','bias','sign','K','fault','gap'))
foot={keys(r):r for r in table('floor')}
wheel=300*9.80665
bearing=2320*56/29.5
print('Illustrative single-station wheel and bearing vertical references %.1f and %.1f N. Neither rates a landing.'%(wheel,bearing))
for g in (2,4,6):
 v=[]
 for r in table('shock'):
  if r['case']!='T4' or float(r['stroke'])!=1 or int(r['gap'])!=g:continue
  x=foot[keys(r)];F=float(r['vertical'])
  # Same quasi-static proxy F*(gap+stroke)/stroke. Solve the inverse directly.
  assert abs(float(r['mean'])-F*(g+1))<1e-6
  floor=float(x['floor_mm'])
  assert abs(float(r['floor_margin'])-floor+1)<1.e-6
  req=F*g/(wheel-F); reqb=F*g/(bearing-F)
  v.append((r,floor,req,reqb))
 assert len(v)==36
 print('gap %d, RF, n=%d: positive cheek margin %d; stroke to fit wheel comparison %d, bearing alone %d, 0.5 mm and wheel %d'%(
 g,len(v),sum(y>0 for _,y,a,b in v),sum(y>a for _,y,a,b in v),sum(y>b for _,y,a,b in v),sum(y>.5 and .5>=a for _,y,a,b in v)))
 if g==4:
  for r,y,a,b in v:
   if (r['cfg'],int(r['bias']),int(r['K']))==('guard',0,180):
    print('  sign %s: proxy reaction %.2f N, spare %.3f mm vs wheel stroke %.3f, bearing stroke %.3f'%(r['sign'],float(r['vertical']),y,a,b))
    assert y<min(a,b)
print('Full component work sharing, material deformation, impact ratings and contact history unknown.')


events=[r for r in table('shock') if r['case']=='T2F' and float(r['gap'])==4 and float(r['stroke'])==.5]
worst=max(events,key=lambda r:float(r['vertical']))
print('T2F, 4 mm gap / 0.5 stroke. Max reaction %.2f N, single bearing mean proxy %.2f N vs 2320 static'%(float(worst['vertical']),float(worst['vertical'])*9*29.5/56))
