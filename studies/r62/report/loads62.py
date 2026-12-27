# SPDX-License-Identifier: MIT
"""Independent upper load, missing support and accessory mass checks. SI and mm."""
from pathlib import Path
import csv, math, sys
gdir,sdir=map(Path,sys.argv[1:])
def table(p):
 with p.open(encoding='utf8') as f:return list(csv.DictReader(f))
def close(x,y):
 assert abs(x-float(y))<1e-5,(x,y)
G=9.80665
# Follow the conditional exchange on G59 M56 separately.
updates=table(gdir/'changes.csv')
reach=next(r for r in table(gdir/'top.csv') if r['pose']=='reach500' and r['case']=='level')
m0=112.2601701225691+sum(float(r['kg']) for r in updates)
close(m0,reach['m'])
r,p=[float(reach[k])*G*m0/1000 for k in ('dy','dx')];r=-r
close(math.hypot(r,p),reach['resultant'])
print(f'M56 L32 carried {m0:.4f} kg. Reach bend {math.hypot(r,p):.3f} Nm.')
# Remove +X -Y pad. The opposite corner unloads in proportion to
# the normal resultant offset from the remaining contact diagonal.
def uplift(roll,pitch,a,b):
 return .5*(roll/b+pitch/a)
for k,v,w in [('level',r,p),('contact',r,p+22.2*.697),('static2g',2*r,2*p)]:
 u=uplift(v,w,.110,.120)
 close(u,next(t for t in table(gdir/'receiver.csv') if (t['pose'],t['case'],t['lost'])==('reach500',k,'RF'))['lift_N'])
 print(f'  {k}, RF pad lost: reference pattern {u:.1f} N, full 470 square {uplift(v,w,.235,.235):.1f} N opposite tie tension')
# Actual S57 upper BOM delta, independent of prior pad positions.
basis=table(sdir/'basis.csv')
vectors=[[float(row[k])for k in ('kg','mx_kgmm','my_kgmm','mz_kgmm')] for row in basis]
assert len(vectors)==5
close(m0,vectors[0][0])
close(sum(float(t['after_kg'])-float(t['before_kg'])for t in table(sdir/'changes.csv')),vectors[2][0])
def Vsum(*vecs):return [sum(c) for c in zip(*vecs)]
for key,d in [('credited',3),('withheld',4),('rated_test',4)]:
 m,mx,my,mz=Vsum(*vectors[:d],vectors[4])
 if key=='rated_test':
  # Conditional growth placed high, forward, toward the arm. S57 stress profile only.
  m,mx,my,mz=Vsum((m,mx,my,mz),[(100-m)*t for t in (1,180,-240,800)])
 x,y,z=mx/m+4,my/m,mz/m-233
 print(f'S57 L37 {key}: reach mass {m:.3f} kg, base included {m+28:.3f}, B30 slack {100-m:.3f}, hypothetical V1 slack {100-m-(9.6+2.229-6):+.3f} kg')
 for event in ('dead','handle','retained'):
  ref=next(row for row in table(sdir/'load_summary.csv') if (row['case'],row['event'])==(key,event))
  grade=0 if event=='dead' else .02
  force=0 if event=='dead' else 22.2
  normal=m*G/math.hypot(1,grade)
  longitudinal=normal*grade+(.10*m*G if event=='retained' else 0)
  # Positive y headings point away from the arm. All corner signs
  # sampled except for the two reference cases which use nominal CG.
  corners=[(0,0,0)]+([(i,j,24) for i in (-24,24) for j in (-24,24)] if event=='retained' else [])
  trials=[]
  for i,j,k in corners:
   for a in range(0,360,5):
    fx,fy=force*math.cos(math.radians(a)),force*math.sin(math.radians(a))
    roll=(-normal*(y+j)-767*fy)/1000
    pitch=(normal*(x+i)+longitudinal*(z+k)+767*fx)/1000
    yaw=(-(y+j)*longitudinal+500*fy+263*fx)/1000
    hinge=pitch-.004*normal
    trials.append([math.hypot(roll,pitch),abs(yaw),max(0,(hinge-.062*normal)/.124),uplift(roll,hinge,.062,.144),a])
  maxima=[max(t[j] for t in trials) for j in range(4)]
  for val,tgt in zip(maxima,['bending_Nm','yaw_Nm','pitch_lift_N']):close(val,ref[tgt])
  print('  '+event+': deck bend %.2f Nm, abs yaw %.2f Nm, line uplift %.1f N, RF pedestal lost opposite group %.1f N'%tuple(maxima))
# Compare G59 challenge demands with unmodified catalog boxes. Candidate gross
# loads are illustrations for a common upper, no alternate integration credits.
m=sum(o[0] for o in vectors[:4])
for t in table(gdir/'commercial.csv'):
 if t['candidate'].endswith('_center'):
  print(f"{t['candidate']}: payload slack with S57 upper, credit withheld {float(t['payload'])-m:.2f} kg. G57 16-item screening clashes {t['count']}.")

