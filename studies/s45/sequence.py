# SPDX-License-Identifier: MIT
"""Conditional early fit. Original radial sector directions as in order.py."""
from common import *
import sys
A=load(Path('collar/draft.zip').read_bytes())
bb={k:bbox(v)for k,v in A.items()}
ex=out/'late-crown.txt'
if len(sys.argv)>1:
 z=frozen(sys.argv[1],'8f179f7dfc2cd6c3b3b28d25509107801c27d863435cb094469953fda76aac39')
 ex.write_text(''.join(q['id']+'\n'for q in read(z.read('L21-mass.csv')) if q['group']in ('upper','spinning crown') and q['id']in A))
crown=set(ex.read_text().splitlines())|{j for j in A if j.startswith('split')}
arm={j for j in A if norm(j).startswith(('G28_','R9_','V25_','G44_','G23_','bezel_arm','bezel_bar','trim_forearm'))}
q4={j for j in A if j.startswith(('994-','995-','1446-','1447-'))}
decor={j for j in A if norm(j).startswith(('S9_brow','S9_stripe','S9_slash','S9_indicator','S9_shadow'))}
loose={j for j in A if any('T9_'+norm(q)[3:]in j and j.endswith(('_clip','_M3')) for q in q4)}
stages=[];pairs=[];omit=[]
def test(stage,k,d,v,skip):
 a=A[k].translate(v);b=bbox(a);count=hits=0;who=[]
 if d==0:omit.extend([[stage,k,j]for j in sorted(skip)])
 for j,q in A.items():
  if j==k or j in skip or not near(bb[j],b):continue
  count+=1;mm=round(common(a,q),6)
  pairs.append([stage,k,d,j,mm])
  if mm>.0001:hits+=1;who.append(j)
 stages.append([stage,k,d,count,hits,' '.join(who)])
p=[(76,111),(-76,111),(-76,-111),(76,-111)]
for seq,i in enumerate([1,3,0,2]):
 x,y=p[i];r=math.hypot(x,y)
 skip=arm|loose|decor|q4|crown|{j for j in A if j.startswith(('J23_low','J23_high')) or j in ['J23_shell'+str(n) for n in [1,3,0,2][seq+1:]]}
 for d in (0,.5,1,2,3,4,6,8,12,15,20,25,35,45,65,95,125,155):
  test('before crown','J23_shell'+str(i),d,(d*x/r,d*y/r,0),skip)
for k in sorted(q4):
 for d in (0,.5,1,2,4,6,8,10,12,15,20,24,30,40,50,64,80,100,135,165,195):
  test('before shoulder',k,d,(0,d,0) if k.endswith('_L') else ((1 if 'front'in k else -1)*d,0,0),arm|loose|decor)
wr('sequence','stage moving shift_mm close hits blockers',stages)
wr('sequence-detail','stage moving shift_mm other mm3',pairs)
wr('sequence-omissions','stage moving absent',omit)
for stage in sorted({s[0]for s in stages}):
 rows=[r for r in stages if r[0]==stage]
 print(stage,len(rows),sum(r[3]for r in rows),sum(r[4]>0 for r in rows),set(j for r in rows for j in r[5].split()))
