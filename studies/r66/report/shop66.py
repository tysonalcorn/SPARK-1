# SPDX-License-Identifier: MIT
"""Track common references once and charge only one shop planning mode."""
from decimal import Decimal as D
from pathlib import Path
import sys,csv
P=Path(sys.argv[1])
def rows(k):
 with (P/(k+'43.csv')).open()as f:return list(csv.DictReader(f))
q=rows('BOM');s=rows('shop')
def tot(a,k):return sum(D(r[k])for r in a)
two=D('.01')
for r in rows('cost'):
 label=r['option'];m=r['case']
 wanted={'support','head','audio','rails'}
 if label!='parked':wanted.add('yaw')
 else:wanted.add('stationary')
 if label=='light':wanted.remove('rails')
 if label=='output_only':wanted-={'head','audio'}
 shop=[i for i in s if i['group']in wanted and i['mode']==m]
 merch=[i for i in q if i['group']in wanted]
 ref=tot([i for i in merch if i['currency']=='USD'],'extended')
 eur=tot([i for i in merch if i['currency']=='EUR'],'extended')
 assert abs(ref-D(r['reference']))<=two
 assert len([x for x in merch if x['currency']=='TBD'])==int(r['unknown_lines'])
 assert not any(i['currency'] not in ('USD','EUR','TBD')for i in merch)
 assert len(set(i['operation'] for i in shop))==len(shop)
 labor=tot(shop,'labor');hrs=tot(shop,'hours');mat=tot(shop,'allowance')
 incl=tot([i for i in merch if i['lot']in ('L43-001','L43-002','L43-003')],'extended')
 assert incl==D('65.34')
 subtotal=ref+mat
 tax=D(0) if m=='lean'else D('.08')*(subtotal-incl)
 partial=(subtotal+tax+labor+D(r['shipping'])).quantize(two)
 diff=D(r['partial_assembled'])-partial
 print(label,m,'ref',ref,'hours',hrs,tot(shop,'owner_hours'),'supplies',mat,'USD partial',partial,'EUR',eur,'open',r['unknown_lines'],'source minus rebuilt USD',diff)
 if abs(diff)>two:
  # Verify signature of inadvertently selecting both shop modes in a single case.
  lean=[i for i in s if i['group']in wanted and i['mode']=='lean']
  assert m=='planning' and tot(lean,'hours')+hrs==D(r['paid_h'])
  assert mat+tot(lean,'allowance')==D(r['shop_material'])
  assert abs(diff-D('1.08')*tot(lean,'allowance')-D('90')*tot(lean,'hours'))<=two
  print('source combines both shop modes. Do not add lean hours or allowances to planning.')

