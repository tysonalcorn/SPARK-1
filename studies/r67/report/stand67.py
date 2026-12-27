# SPDX-License-Identifier: MIT
"""Projected support under symmetric joint losses. Excludes off-center tool and fixture loads."""
from pathlib import Path
import csv,sys
E=Path(sys.argv[1])
def rows(n):
 with (E/(n+'.csv')).open()as f:return list(csv.DictReader(f))
for host in ('','S_'):
 inputs={r['id']:list(map(float,r['bounds'].split()))for r in rows(host+'transfer0')}
 xmin,y,z,xmax,Y,Z=inputs['D58_base'];x0=(xmin+xmax)/2
 assert x0==-13.5
 print('G64' if not host else 'S61', 'inert cradle')
 for fault in ('full','inner','outer','end_segment_loss','rear'):
  contacts=[]
  for k,p in inputs.items():
   if not k.startswith(('outer','inner')) or not k.endswith('_1'):continue
   if k.startswith(fault) or fault=='end_segment_loss'and '_1_'in k or fault=='rear'and '_0_'in k:continue
   assert inputs[k[:-1]+'-1'][0]==p[0]
   contacts.append((p[0],p[3],(p[1]+p[4])/2))
  for ag in (0,.1,.2,.25):
   # Two-axis paired rows share the same interval. Surviving polygon is a rectangle.
   got=[];half=20+93*ag
   for pos in range(504):
    ends=[(max(a,xmin-pos),min(b,xmax-pos),side)for a,b,side in contacts if min(b,xmax-pos)-max(a,xmin-pos)>=5]
    if ends:
     lo=min(a for a,b,s in ends);hi=max(b for a,b,s in ends);side=max(s for a,b,s in ends)
     got.append((pos,min(side,x0-pos-lo,hi-x0+pos)-half))
   result=next(r for r in rows('holding')if r['host']==host and r['loss']==fault and float(r['ag'])==ag)
   fail=[pos for pos,x in got if x<0];gap=min(x for pos,x in got)
   assert int(result['support_void'])==504-len(got) and int(result['outside'])==len(fail)
   assert abs(float(result['min_mm'])-gap)<1.e-6
   if ag==.2:print('%-16s void %3d  unstable %3d  worst nonvoid %6.2f mm'%(fault,504-len(got),len(fail),gap))
   if fault=='end_segment_loss' and ag==.2:print('  front projection needs x >= %.1f mm with zero tolerance, first failing interval %d..%d mm'%(x0+half,min(fail),max(fail)))
 # +/-43 mm nominal support after outside pair lost. An edge-only load 5 mm inwards is a separate adverse case.
 print('Inner 10 mm pad, inward-edge-only vs midline at 0.2g: %.2f vs %.2f mm. No service approval.'%(inputs['inner_0_1'][1]-38.6,43.-38.6))

