# SPDX-License-Identifier: MIT
"""Rebuild the alternative upper debit independently from public-study CSVs. No private input."""
from pathlib import Path
import csv,sys
S,G,E=map(Path,sys.argv[1:])
def read(root,n):
 with (root/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def near(a,b):assert abs(float(a)-float(b))<8e-6,(a,b)
delta=[r for r in read(G.parent/'basis','L43_delta')if r['group']=='base']
gone={r['id']for r in delta if float(r['kg'])<=0}
new={r['id']for r in delta if float(r['kg'])>0}
ids={r['id']for r in read(G,'G65')}
assert len(ids)==2652 and len(gone)==101 and len(new)==53 and gone<=ids and not new&ids
signed=read(G.parent/'basis','signed')
assert not (new|gone)&{r['id']for r in signed}
# Older G63 travel base is a published observation. Apply the replacement ledger only once.
park=117.28171756+sum(float(r['kg'])for r in signed)
near(park,126.84626946)
h=next(r for r in read(S.parent/'in','L43_head43')if r['variant']=='direct' and r['configuration']=='with 3 devices')
debit=sum(float(r['kg'])for r in delta)
near(debit,h['change'])
v=next(r for r in read(E,'mass')if r['mode']=='plan'and r['key']=='guard')
near(v['head_delta'],float(h['net_output'])+float(h['devices']))
for r in read(S,'EEparts'):near(r['L43park'],debit)
print('G65 counts 101 former / 0 new. Arithmetic change %+.6f kg. Do not apply to S rows or L44.'%debit)
D=[r for r in read(E,'stages')if (r['mode'],r['route'],r['key'])==('plan','mixed3','guard')]
assert len(D)==18
for name,n in [('T0',0),('T2F',2),('T4',4)]:
 row=next(r for r in read(G,'mass') if (r['case'],r['pose'],r['cfg'])==(name,'park','guard'))
 m=float(row['kg'])+debit
 scale=m/float(v['kg'])
 base=0;moving=0
 for r in D:
  t=float(r['s'])/3600
  move=int(r['move'])
  q=float(r['Nm'])
  if 0<q<5:q*=scale
  # Keep discrete peaks. Scale the moving floor above electronics idle only.
  wire=2.34*((q/2.36)**2+4*move)
  mot=9.6+max(4*q+wire,(float(r['required_floor'])-9.6)*scale)
  base+=t*(float(r['D'])+mot-float(r['mot_W']))
  moving+=t*move
 cap=(1355.4-3.281*39.5)*.544
 for label,hours in [('half',1.5),('moving',moving)]:
  load=base+n*4.7*hours/.89
  if label=='half':near(round(cap-load,3),[1.343,-21.052,-43.447][n//2])
  print('%-4s %s mass %.3f kg, drive %.3f Wh, margin %+.3f Wh'%(name,label,m,load,cap-load))

