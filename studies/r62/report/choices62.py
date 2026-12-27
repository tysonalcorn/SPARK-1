# SPDX-License-Identifier: MIT
"""Compatibility screens. Different controls, packs and mechanics remain alternatives."""
from pathlib import Path
import csv,math,sys
l,g,s=map(Path,sys.argv[1:])
def rows(p):
 with p.open(encoding='utf8')as f:return list(csv.DictReader(f))
def unique(data,n):assert len({r[n]for r in data})==len(data)
def close(a,b):assert abs(float(a)-float(b))<.00001,(a,b)
m=rows(s/'signed.csv')
unique(m,'identity')
lots=rows(s/'lots.csv');unique(lots,'id')
print('Signed identities',len(m),'scope lines',len(lots),'unpriced',sum(a['reference_amount']=='TBD' for a in lots),'including superseded and open scope')
print('Price references only',[(a['id'],a['qty'],a['reference_amount'],a['currency'])for a in lots if a['reference_amount']!='TBD'])
c,w=[sum(float(r[tag+'_delta_kg'])for r in m)-28 for tag in ('conditional','withheld')]
for k,n in [('credited',c),('withheld',w)]:close(n,next(row['load_kg']for row in rows(s/'load_summary.csv') if row['case']==k))
l38=rows(l/'mass38.csv');a=next(t for t in l38 if t['basis']=='U30 XINK');b=next(t for t in l38 if t['basis']=='V1 X100M upper only')
cost=float(b['C37_sensitivity_kg'])-float(a['C37_sensitivity_kg'])
trim=sum(float(r['delta_g'])for r in rows(l/'delta38.csv'))/1000
close(trim,a['C38_trim_delta'])
brake=float(a['rejected_partial'])-float(a['C37_sensitivity_kg'])
print(f'Versus C37, C38 trim {trim*1000:+.4f} g, rejected stack with trim {brake*1000:+.4f} g. V1 swap {cost:+.5f} kg.')
for key,j in [('S57 U30',0),('U30 trim',trim),('V1 trim',trim+cost),('V1 rejected partial',brake+cost)]:
 print(f'{key} headroom {100-c-j:+.4f} / {100-w-j:+.4f} kg (credit applied / withheld)')
print('RANGER AIR: 80 kg headroom even after deleting 6 kg U30 outright %.3f / %.3f kg'%(80-c+6,80-w+6))
print('24 V at 25 A shortfall vs EE60 673.46 W comparison %.2f W'%(673.46-24*25))
print('Woosh nominal 48 V x 40 Ah shortfall vs 2153.86 Wh EE60 upper-only %.2f Wh assuming unity conversion and no drive'%(2153.86-48*40))
for r in rows(l/'XINK38.csv'):
 if r['logic']=='18' and r['stage']in ('guide','cold'):
  wh=float(r['calc_Wh'])
  close(783.36-wh,r['margin_Wh'])
  close(599.04-wh,r['cold'])
  print('L38 %s %s upper %.2f Wh. 85/65 percent temperature margins %+0.2f / %+0.2f Wh'%(r['route'],r['stage'],wh,783.36-wh,599.04-wh))
# G59 mobility input identities and reference challenges
pair=rows(g/'paired.csv')
for road in ['low','high']:
 cells=[row for row in pair if row['tag']=='six_core70_V2' and abs(float(row['h']))==12.7 and row['road']==road]
 assert len(cells)==4
 print(road,'12.7 mm, both signs/directions of 108. Variable, catalog and constant target', [sum(int(r[k])for r in cells) for k in ['variable','catalog','adjusted180']])
# Compare the zero-gap and 2 mm root setbacks on the former M56 web. No S57 stiffness conclusion.
for key in ['root_only','root_gap2']:
 row=next(t for t in rows(g/'web.csv') if t['layout']==key and t['arms']=='1' and t['K']=='2')
 d=float(row['web_start'])-235
 travel=7.96*9.80665*2/(3*69000)*((90**3-(90-d)**3)/20+((90-d)**3-18**3)/3242+18**3/20)
 close(travel,row['elastic_tip_mm'])
 print(f'M56 {key}, one path, twice gravity: elastic comparison {travel:.3f} mm')
# Torsional term with two uncoupled 15 x 12 flanges from S57. No warping correction.
j=2*15*12**3*(1/3-.21*12/15*(1-(12/15)**4/12))
for r in rows(s/'section.csv'):
 if r['scope_kg']=='7.96':
  load=7.96*9.80665*float(r['g'])
  defl=load*86**2*189.5/(26000*j)
  close(defl,r['offset_mm'])
  print('S57 torsional offset at',r['g'],'g, %.4f mm'%defl)

