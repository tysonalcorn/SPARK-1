"""Independent EE45 head-to-drive handoff and split mission sensitivity."""
from paired import *
import math
p=Path('inputs/SPARK-1-EE45-review.zip')
assert sha(p.read_bytes())=='535e6a62d65419dc3532c05a359675b60748874f2689ae38bfd697bd54362073'
e=zipfile.ZipFile(p)
assert not e.testzip()
audit=[]
for n in e.namelist():
 b=e.read(n); r=csvs(b)if n.endswith('.csv')else []
 if r and 'release'in r[0]:assert all(q['release']=='0'for q in r)
 audit.append(dict(path=n,bytes=len(b),sha256=sha(b),rows=len(r)))
put('EE45-audit',audit);print('Files',len(audit),'rows',sum(r['rows']for r in audit))
def rd(tag):
 return csvs(e.read('hardware/electrical/ee45/results/'+tag+'.csv'))
def vec(m,x,y,z):return m*np.array([1.,x,y,z])
# Remove the reference chassis and insert the four projected wheels and the two lower allowances.
poses={q['pose']:q for q in rd('positions') if [q[k]for k in ('masses','layout','deck','N10','heat')]==['mid','panel','low','0','working']}
errors=[];mat=[]
for q in rd('G44-handoff'):
 n=q['pose']; b=poses[n];W=float(q['wheel_kg']);B=float(q['bay_kg'])
 uv=vec(*[float(b[k])for k in ('kg','x','y','z')])-vec(60,0,0,103)+vec(4*W,-8,0,67.5)+vec(B,0,0,205)+vec(5.3,26,0,85.5)
 if n=='park':uv+=vec(.5,-12.6,-265,930)
 elif n in ('tray6','dock1012'):uv[2]+=float(b['object_kg'])*2
 errors.extend([abs(uv[0]-float(q['EE45_kg'])),*abs(uv[1:]/uv[0]-[float(q[k])for k in 'xyz'])])
 if W==5 and B==20:mat.append((n,round(uv[0],5),round(uv[-1]/uv[0],4)))
print('Matched drive handoff',len(errors)//4,'max mm or kg',max(errors),'5/20',mat)
assert max(errors)<1e-5
ph=rd('phase')
cases=[];res=[]
for o in rd('outings'):
 mode,hold=o['mode'],o['hold']
 seg=[q for q in ph if q['profile']==mode and q['hold']==hold and q['separate']=='0']
 rooms=int(o['rooms']);recheck=(rooms+3)//4;visits=rooms+recheck
 # Fraction of work retained in each single outing. All fixed work repeats even for a shorter trip.
 frac={'interroom':rooms/24,'quality check':rooms/24,'moving scan':rooms/24,'moving revisit':recheck/6,
 'door wait':(visits+12)/42,'restart':(visits+7)/37,'authorized export':(7*rooms+6*recheck)/204}
 frac.update({k:visits/30 for k in ('door contact','door path','door sill','pivot')})
 t,w=[sum(float(q[k])*frac.get(q['phase'],1)for q in seg)for k in ('sec','N40_Wh')]
 res.extend([abs(w-float(o['leg_Wh'])),abs(t/60-float(o['leg_min']))])
 if rooms not in (8,12,24):continue
 h=t/3600;cnt=24//rooms
 # A 65% usable stress and the same 20% reserve change dispatch energy to 998.4 Wh.
 cases.append(dict(profile=mode,load=hold,rooms_per_leg=rooms,legs=cnt,minutes_per_leg=round(t/60,3),Wh_per_leg=round(w,3),margin75=round(1152-w,3),margin65=round(998.4-w,3),
 minimum_usable_fraction=round(w/1536,5),added_W_before_deficit=round((1152-w)/h,3),total_min=round(t*cnt/60,3),total_Wh=round(cnt*w,3),leg_charge_minimum_h=round(w/546,3),
 upper_3h_uniform_Wh=round(3*w/h,3),upper_4h_uniform_Wh=round(4*w/h,3),max_lower_W_total_960Wh_one_pack=round(576/(cnt*h),2),max_lower_W_per_leg_960Wh=round(576/h,2),release=0))
print('Time and energy agreement for outings',len(res)//2,max(res))
assert max(res)<.0001
put('continuation',cases)
for m in cases:
 if m['profile']=='stress'and m['load']=='future':print(m)
print('three and four hour average upper W at .75 and .65 usable with .8 dispatch',[(u,h,u*.8*1920/h) for u in (.75,.65)for h in (3,4)])
