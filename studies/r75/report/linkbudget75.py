# SPDX-License-Identifier: MIT
"""Reconcile distinct L52 loop assumptions and EE75 electrical and material scenarios."""
from pathlib import Path
import csv,sys,math,re
h,j=map(Path,sys.argv[1:])
def rows(d,k):
    with (d/(k+'.csv')).open()as f:return list(csv.DictReader(f))
a=rows(h,'contact52')
assert len(a)==64
over=0
for r in a:
    amps,rc,R,P,eta,V=map(float,[r[k] for k in ['A','assumed_each_contact_Ohm','loop','rail_W','eff','V']])
    assert abs(amps*(V-amps*R)*eta-P)<1e-6
    assert abs(R-2*rc-float(r['wire_and_other_R_left']))<1e-6
    assert (R<2*rc)==(r['budget_consistent']=='0')
    over+=int(R<2*rc)
print(f'{over}/64 L52 contact cases overspend the assumed loop resistance even without wire.')
b=rows(j,'bench')
for r in b:
    temp=float(r['conductor_C'])
    cu=2*.03331*(1+.00393*(temp-20))
    assert abs(cu+2*float(r['contact'])-float(r['R_loop']))<1e-7
print('Two 40 milliohm contacts leave 40 milliohms of the 0.12 ohm case. EE75 wire alone at 20 C uses 66.62 milliohms.')
assert all(float(r['R_loop'])>.12 for r in b if float(r['contact'])==.04)
print(f'Largest modeled motion current across the different sets, L52 {max(float(r["A"])for r in a):.4f} A and EE75 {max(float(r["current"])for r in b):.4f} A. No current or thermal rating.')
slice_rows={r['id']:r for r in rows(h,'slices52')}
quant={r['item']:r for r in rows(h,'material52')}
assert set(slice_rows)==set(quant) and len(quant)==5
for k,r in slice_rows.items():
    assert r['g']==quant[k]['g'] and quant[k]['already_in_pool']=='1'
    assert abs(float(r['g'])*.022-float(quant[k]['material_only']))<.000051
def time(r):
    coeff={'h':3600,'m':60,'s':1}
    return sum(int(n)*coeff[u]for n,u in re.findall(r'(\d+)([hms])',r['estimated']))
g=sum(float(r['g']) for k,r in slice_rows.items() if k!='face_down')
s=sum(time(r)for k,r in slice_rows.items() if k!='face_down')
print(f'Face-up, crown and two coupons only {g:.2f} g and {s} s. Choosing face down instead adds {float(slice_rows["face_down"]["g"])-float(slice_rows["face_up"]["g"]):.2f} g and {time(slice_rows["face_down"])-time(slice_rows["face_up"])} s.')
print('Reported slicer outputs, no slicing replay, material already covered. No price addition.')
cases=rows(h,'usb52')
passing=0
for r in cases:
    source,amps,span,extra=map(float,(r[k]for k in ('upstream_V','A','length_m','extra_ohm')))
    v=source-amps*(.27+.165+.478*span+extra)
    assert abs(v-float(r['camera_V']))<1e-6 and abs(v-4.75-float(r['margin_V']))<1e-6
    if v>=4.75:passing+=1
    if span==2:assert v<4.75
print(f'USB proxy {passing}/{len(cases)} reach 4.75 V. At 2 m the best is 4.7218 V. No camera or link credit.')
