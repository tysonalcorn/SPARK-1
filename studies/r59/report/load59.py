"""Static geometry and load contingency checks only. No component selection or physical qualification."""
import csv,sys,math
from pathlib import Path
s=Path(sys.argv[1])
def ary(n):
    return list(csv.DictReader((s/(n+'.csv')).open()))
def count(name):
    a=ary(name)
    assert len(a)==len(set(t['id']for t in a))
    return a
# Map lot ownership to each occurrence exactly once.
m=count('occurrences')
b=count('lots')
occ={k['id']:k['mapped_delta']for k in m if k['mapped_delta']}
refs=[(a['id'],p) for a in b for p in a['occurrences'].split()]
assert len(refs)==len(occ) and dict((k,i)for i,k in refs)==occ
print('S54 bodies, mapped, inherited, unmapped groups',len(m),len(occ),len(m)-len(occ),sum(not r['occurrences']for r in b))
z=ary('contact')
expected=None
for mode in ['rigid','free','short','stuck','drag','edge']:
    a=[t for t in z if t['mode']==mode]
    t0=[tuple(i[j]for j in ('rise','gap','yaw','u'))for i in a]
    if expected is None:expected=set(t0)
    assert expected==set(t0) and len(a)==187
    print('terrain',mode,'lost drive at',sum(int(j['missing'])!=0 for j in a),'of 187','uphill force rows',sum(int(i['balance_up'])for i in a))
r=ary('hardstop')
for a in r:
    if a['result']!='kinematic' or not a['high_catch_N']:continue
    e=float(a['J']);f=float(a['high_catch_N'])
    force=2*(e/.002+f)
    if a['omit']=='[1]' and a['stop']=='fore':
        assert abs(force-float(a['single_ramp_N']))<1.e-5
        print('S54 RF loss, slider travel',a['travel'],'J %.5f, single 2mm ramp %.1f N'%(e,force))
t=[a for a in ary('Kfloor')if a['mode']=='screen']
for h in [0,.5,2]:
    for loss in [1,2]:
        rows=[i for i in t if float(i['crush'])==h and len(i['omit'].split(','))==loss]
        assert len(rows)==36
        print('K-screen stroke mm',h,'tire losses',loss,'metal contact',sum(float(i['mm3'])>1.e-6 for i in rows),'of 36')
a=[i for i in t if i['omit']=='[1]'and int(i['dx'])==int(i['dy'])==0]
x,y=sorted(a,key=lambda t:float(t['crush']))[:2]
assert float(x['clearance'])>0>float(y['clearance']) and float(y['mm3'])>0
print('K RF at nominal CG, no crush %.6f mm, 0.5 mm crush %.6f mm. If all %.4f J went into one linear 0.5 mm absorber, peak before further fall work %.1f N'%(float(x['clearance']),float(y['clearance']),float(x['Joule']),2*float(x['Joule'])/.0005))
print('Displacement and energy path are model variables. This is neither a stroke allowance nor an arrest rating.')

