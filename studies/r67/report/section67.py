# SPDX-License-Identifier: MIT
"""Work-energy and section comparisons. Rectangular sections, static force and ideal elastic closure."""
import csv, sys, math
from pathlib import Path
S,L=map(Path,sys.argv[1:])
def read(d,n):
 with (d/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def check(a,b):assert math.isclose(a,float(b),abs_tol=2e-6,rel_tol=2e-7),(a,b)
c={}
for r in read(S,'root'):
 x,w,d,l=map(float,(r['from_receiver_mm'],r['width'],r['depth'],r['arm']))
 if x==32:
  k=6*(l-x)/(d*d*w);check(k,r['MPa_per_N']);c[r['plan'],r['station']]=k
rows=read(S,'section')
assert len(c)==8 and len(rows)==2880
for r in rows:
 V=float(r['steady_N']);j=float(r['J'])
 P=2*(V+j/.002);check(P,r['peak_N'])
 k=c.get((r['plan'],r['station']))
 if k:check(P*k,r['peak_MPa'])
 else:check(P*.0228,r['twist_Nm']);check(P*.0128,r['stud_Nm'])
for plan in ['UK','UR','CK','CR']:
 ref=[r for r in rows if r['plan']==plan and r['pose']=='park' and r['gap']=='6' and r['slope_plus_a']=='0.07']
 peak=max(ref,key=lambda r:float(r['peak_N']))
 print(plan,'park gap6mm +0.07 peak',peak['station'],round(float(peak['peak_N']),1),'N, section max MPa or twist Nm',round(max(float(r['peak_MPa'] or r['twist_Nm'])for r in ref),1),'all cases peak N',round(max(float(r['peak_N'])for r in rows if r['plan']==plan),1))
u={(r['event'],r['case']):float(r['uplift'])for r in read(L,'envelope44')if r['support']=='lost'}
h=read(L,'heelLoads44');stress={}
for r in h:
 e=r['event'];a=r['case'];p,w,z=map(float,(r['R'],r['width'],r['centroid']))
 t=p-117.75
 # Force couple at radius 106. Signed distance to root centroid gives eccentric stress.
 n=u[e,a]*11.3/(z-106);sigma=n/(w*t)*(1+6*(p-t/2-z)/t)
 check(n,r['toe']);check(sigma,r['heel_MPa'])
 if p==122:stress[e,a,z]=sigma
for e in ['wheel_3ms','combined']:
 for a in ['legacy','gap_1p82_stroke_p4']:
  print('R122',e,a,'heel MPa at 114.9,116.2,117.4',*(round(stress[e,a,z],2)for z in [114.9,116.2,117.4]))
fit=[r for r in read(L,'heelFit44')if float(r['R'])==122]
assert len(fit)==4 and sum(int(r['hits'])for r in fit)==0
print('R122 total g added',round(sum(float(r['grams'])for r in fit),3),'cotter radius mm/hits',[(r['radius'],r['hits'])for r in read(L,'heelTool44')])
print(len(rows),'load cases,',len(h),'heel trials. No impact allowable or physical validation.')
