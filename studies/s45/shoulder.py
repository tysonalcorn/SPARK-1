# SPDX-License-Identifier: MIT
"""Sequence experiment. Compare the bare shoulder webs from the side before the housing. No in-place removal assumed."""
from common import *
D=load(Path('collar/draft.zip').read_bytes())
web={k:v for k,v in D.items() if k in ('1943-G28_R_web-1','1946-G28_R_web1')}
assert len(web)==2
# Only the metal webs, before their cup, shield, fasteners and arm. Check every retained proximal assembly component.
ob={k:v for k,v in D.items() if not norm(k).startswith(('G28_','R9_','V25_','G44_','G23_','bezel_arm','bezel_bar','trim_forearm'))}
B={k:bbox(v)for k,v in ob.items()}
rows=[]
for k,v in web.items():
 for d in (0,.5,2,5,10,15,22,29,35,45,60,80):
    a=v.translate((0,-d,0));m=bbox(a)
    for j,s in ob.items():
        if near(B[j],m):rows.append([k,d,j,round(common(a,s),6)])
    wr('web-entry','part withdrawal_mm other mm3',rows)
print('pairs',len(rows),'hits',len([r for r in rows if r[-1]>.0001]),sorted(set(r[2]for r in rows if r[-1]>.0001)))
