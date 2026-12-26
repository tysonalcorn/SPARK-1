# SPDX-License-Identifier: MIT
"""Cross-check the reviewed S30 occurrence accounting. Run with same arguments as mass44.py."""
import csv,hashlib,sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
stage=Path(sys.argv[1])
def read(p):return list(csv.DictReader(p.open()))
def save(name,data):
    with (root/name).open('w',newline='')as f:
        w=csv.DictWriter(f,list(data[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(data)
b=read(stage/'BOM.csv')
p=read(stage/'studies/s43/results/paired-index.csv')
m=read(root/'mass44.csv')
assert len(set(r['id']for r in m))==1247
assert {r['id'] for r in p if r['id'][0].isdigit()}=={r['id']for r in m}
assert sum(r['post_in_L21']=='1'for r in m)==6
assert sum(r['method']=='mesh'for r in m)==43
assert sum(r['method']=='exclusion'for r in m)==5
assert sum(r['method']=='owner allowance'for r in m)==4
assert all(float(r['low_g'])<=float(r['mid_g'])<=float(r['high_g']) for r in m)
assert all(float(r['mid_g'])>0 or r['method'] in ('exclusion','owner allowance')for r in m)
assert all(float(r['z_lo'])-.01<=float(r['cad_z'])<=float(r['z_hi'])+.01 for r in m)
assert abs(sum(float(r['mid_g'])for r in m if r['line_id'].startswith('E-G-'))-2350)<1e-4
def retained(r):return r['post_in_L21']=='0' and r['group']not in('02-carriers','03-battery')
s=[r for r in m if retained(r)]
assert len(s)==1129
def weight(s,key='mid_g'):return round(sum(float(r[key])for r in s),6)
assert abs(weight(s)-25609.459111)<.0001
assert abs(weight(m)-40993.027138)<.0001
ranking=[]
for k in sorted(set(r['line_id'] for r in s)):
    q=[r for r in s if r['line_id']==k]
    w=weight(q)
    ranking.append(dict(line_id=k,part=next(r['item'] for r in b if r['line_id']==k),bodies=len(q),low_g=weight(q,'low_g'),mid_g=w,
      high_g=weight(q,'high_g'),cad_z_mm=round(sum(float(z['mid_g'])*float(z['cad_z'])for z in q)/w,4) if w else 'NA',release=0))
save('rank44.csv',sorted(ranking,key=lambda r:-r['mid_g']))
zero=[]
for r in b:
    if r['scope']!='Vehicle' or r['cad_records']!='0':continue
    k=r['line_id']
    owners={'E-HAND':'ME-30 grip allowance only. Remaining contact and tool scope open','PWR-05':'Retire S30 battery and housing set before replacement',
        'PWR-06':'E-UB or E-UL-US overlap. Reassign actual converter first','PWR-07':'E-UB E-UL-US E-UM overlap',
        'PWR-08':'E-UA overlap','PWR-09':'E-SR first device','PWR-10':'E-SR second device. New logic unresolved',
        'PWR-13':'PWR-12 includes four provisional sockets','USB-02':'Charge complete kit including leads once. Four gauge-only IDs excluded',
        'ME-ST01':'FR-004 to FR-007 already include shaped members','ME-ST02':'Offboard service',
        'SKIN-02':'Mesh material included. Do not add feed or offcuts','CARRIAGE':'Offboard cost','SHOP-01':'Offboard service'}
    note=owners.get(k)
    if not note:
        if k in ('E-X1','E-X2','DRV-05','PWR-04'):note='Reconcile with replacement base supply and sensor inventory'
        elif r['system'] in ('Head','Neck','Eye') or k.startswith(('E-H','E-Y','E-CAM','E-J2','E-PCBA')):note='Check against L21 hardware and lead allocation before adding'
        else:note='Unbudgeted in this occurrence subtotal. Allocate independently and remove overlaps'
    zero.append(dict(line_id=k,system=r['system'],item=r['item'],action=note,release=0))
save('no_cad44.csv',zero)
print('Cross-check passed',len(s),'bodies',len(ranking),'rank entries',len(zero),'unmodeled vehicle lines for reconciliation')
