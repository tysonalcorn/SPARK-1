"""S55 digital service and material screen. Pass S55 out and L36 folders."""
from csv import DictReader
from math import sqrt,acos
from collections import Counter
from pathlib import Path
import sys
s,l=map(Path,sys.argv[1:])
def rows(f,root=s):
    return list(DictReader((root/(f+'.csv')).open()))
for label in sorted(set(r['source'] for r in rows('stage'))):
    set0=[r for r in rows('stage') if r['source']==label]
    print(label,len(set0),'staged overlaps',sum(int(r['new_hits'])>0 for r in set0))
assert all(int(r['clashes'])==0 for r in rows('lid_tools'))
print('lid tool samples',len(rows('lid_tools')))
for v in sorted(set(r['stage']for r in rows('access36',l))):
    q=[r for r in rows('access36',l)if r['stage']==v]
    print('A36 stage',v,'clear',sum(int(r['blocks'])==0 for r in q),'of',len(q))
q=[r for r in rows('seats36',l) if float(r['rise'])==0 and float(r['radial'])==.05]
assert len(q)==2 and all(float(r['V'])>0 for r in q)
print('two fixed-height upper M4 seats have positive overlap at 0.05 mm radial shift')
# Upper geometric work for an ideal circular shoe against a flat plane, 17 MPa over the full instantaneous chord.
# No pressure above the 5% slow compression datum is assumed. Dynamic absorption is unknown.
R=69.5
h=.325
seg=R**2*acos(1-h/R)-(R-h)*sqrt(h*(2*R-h))
for side,length in [('L',41.6),('R',62.4)]:
    v=[r for r in rows('compression') if r['side']==side and float(r['length'])==length and float(r['strain'])==.05]
    top=17*length*seg/1000
    assert len(v)==3 and all(top<float(r['upper_work_J']) for r in v)
    print(side,'one shoe upper J within constant 17MPa assumption',round(top,4),'vs single-shoe allocation J',[round(float(r['work_J']),4)for r in v])
    assert min(float(r['work_J'])for r in v)>top
    r=max((r for r in rows('section') if r['side']==side),key=lambda r:float(r['bending_MPa']))
    proxy=6000*float(r['M_Nm'])/(float(r['width'])*float(r['depth'])**2)
    assert abs(proxy-float(r['bending_MPa']))<1e-6
    print(side,'conditional 2mm arrest net bending screen MPa',round(proxy,3),'at x mm',r['x_mm'])
strike=rows('strike')
print('shoe overlaps with pivot and idler screens satisfied',sum(float(r['mm3'])>0 and r['path_over']==r['path_top']=='0' for r in strike),'of',len(strike),'selected witnesses')
print('12.7 rise, nose first, cursor 156, first sampled interference at sink mm',min(float(r['sink']) for r in rows('ground') if float(r['common_mm3'])>0 and float(r['heading'])==1 and float(r['cursor'])==156 and float(r['rise'])==12.7))

