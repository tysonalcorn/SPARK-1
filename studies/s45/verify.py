# SPDX-License-Identifier: MIT
"""Reconcile the inert STEP interfaces, action substitutions, print plates and mass."""
from common import *
from collections import Counter
import sys
D=load((out/'joint.zip').read_bytes())
ref=load(S().read(r+'joint.zip'))
pan=load((out/'panel.zip').read_bytes())
arm=read((out/'action.csv').read_bytes())
rm={x['id']for x in arm if x['disposition']=='replace'}|set(Path('wheels/retire.txt').read_text().splitlines())|{'1711-S25_perch'}
add={x['id']for x in arm if x['disposition']=='include'}|set(Path('loop/result/order.txt').read_text().splitlines())|set(load(Path('wheels/wheel.zip').read_bytes()))
assert len(rm)==36 and len(add)==137
assert (set(ref)-rm)|add==set(D) and len(D)==2065
print(len(D),len(rm),len(add),len(pan),flush=True)
def diff(s,t):
    return max(abs(i-j)for i,j in zip(bbox(s),bbox(t))),abs(s.Volume()-t.Volume())
tally=[];rebuild='--new-step'in sys.argv
for k in set(ref)-rm-set(pan):
    gap,dv=diff(D[k],ref[k]);tally.append([k,gap,dv])
print('retained max',len(tally),max(i[1]for i in tally),max(i[2]for i in tally),flush=True)
wr('carry','id bbox_mm abs_mm3',sorted(tally))
for module,ids in [('actuation',[k for k in D if k in add and not k.startswith(('W45_','S45_','1711-'))]),('panels',list(pan)),('caster-set',[k for k in D if k.startswith('W45_')]),('keel',[k for k in D if k.startswith(('1711-','S45_'))])]:
    f=out/(module+'.step')
    if rebuild:cq.exporters.export(cq.Compound.makeCompound([D[k]for k in ids]),str(f))
    others=cq.importers.importStep(str(f)).val().Solids()
    t=[]
    for n,(k,q) in enumerate(zip(ids,others,strict=True)):
        gap,err=diff(D[k],q)
        t.append([n,k,q.isValid(),gap,err,err/max(1,abs(D[k].Volume()))])
    print(module,len(t),sum(not j[2]for j in t),max(j[3]for j in t),max(j[5]for j in t),flush=True)
    wr('check-'+module,'zero_based id valid bounds_mm abs_mm3 rel_error',t)
m={r['source_id']for r in read(Path('load/cad-map.csv').read_bytes())if r['pack']=='B60'and r['source_id']}
print('ID discrepancy',len(set(D)-m),sorted(set(D)-m)[:31],sorted(m-set(D))[:31],flush=True)

