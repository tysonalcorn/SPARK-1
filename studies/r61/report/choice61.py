"""Portable R61 cross-checks, static comparisons only. Use Python 3.10+ with assertions enabled."""
from pathlib import Path
from math import sqrt,hypot
import csv,sys
s,g=map(Path,sys.argv[1:])
def rows(p):return list(csv.DictReader(p.with_suffix('.csv').open()))
def floats(t,keys):return [float(t[k]) for k in keys.split()]
def check(a,b):assert abs(a-float(b))<1e-5,(a,b)
X,Y=630,629.7
o=s/'out'
cost=rows(o/'planning')
for r in cost:
    initial,drive,new,base=floats(r,'prior_kg exchanged_drives_kg new_modeled_kg OEM_kg')
    trial=initial+drive+new+base
    credit=0 if r['conditional_vault_kg']=='na'else float(r['conditional_vault_kg'])
    check(trial+credit,r['carry_screen_kg'])
    print(r['case'],'kg before vault credit, ending',round(trial,4),round(trial+credit,4))
    if base:
        carried=trial+credit-base
        check(100-carried,r['OEM_payload_margin_kg'])
        check(new,2.70e-6*(44504*6+2*30*174*2+2*58*2*18))
for r in rows(s/'commercial'/'sources'):
    x,y,z,m,cap=floats(r,'L_mm W_mm H_mm base_kg payload_kg')
    # Fixed upper debit is only a common weight sensitivity, not a matched body.
    print(r['ref'],'centred plan margin mm',(X-x)/2,round((Y-y)/2,2),'common upper kg margin, total',round(cap-carried,3),round(carried+m,3))
for r in rows(o/'tongues'):
    m,k,n=floats(r,'kg factor arms')
    f=m*k*9.80665/n
    moment=f*99.5
    check(moment/20,r['cantilever_MPa'])
    check(moment*99.5**2/(3*69000*20),r['linear_tip_mm'])
    if k==1:print('unflanged screen kg, load shares, root MPa, tip mm',m,n,round(moment/20,2),round(float(r['linear_tip_mm']),2))
def load(t):
    return rows(g/'results'/t)
r=next(r for r in load('base_states')if r['tag']=='bank_A36_proxy')
m,x,y,z,b,u,v,t=floats(r,'kg x y z moving rx rz track')
W=m*9.80665/hypot(1,.02)
target=m*.05*9.80665+.02*W
lo=[];hi=[]
for dx in (-24,0,24):
    for dy in (-24,0,24):
        for j in (-2,0,2):
            fl=(1+(y+dy)/t)/2
            Nleft=(153*fl*W+(W*(u+45)+target*(v-47))*b/m+47*target*fl+j*1000)/374
            Nrf=((x+dx+198)*W+z*target)/374-Nleft
            Nrb=(1-fl)*W-Nrf
            lo.append(max(0,target*(1-fl)-Nrb*.2/1.5)*.075)
            hi.append(min(target*(1-fl),Nrf*.2/1.5)*.075)
q=next(r for r in load('control')if r['tag']=='bank_A36_proxy'and floats(r,'dr grade muL muR target')==[1,.02,.6,.2,.05])
for a,l in zip([max(lo),min(hi),max(lo)*1.5],['lo_Nm','hi_Nm','rated']):check(a,q[l])
print('EE59 mass only, low traction RF Nm band and factored minimum',round(max(lo),4),round(min(hi),4),round(max(lo)*1.5,4))
c=1-12.7/75
si=sqrt(1-c*c)
cap=(.65*c-1.5*si)/(1.5*c+.65*si)
d=.09
def solve(dx):
    r=(176-x-dx+(z-75)*12.7/374+(z-12.7)*d)/(374-75*si)
    return ((1-r)*.8/1.5+r*cap-d)*W
a=[solve(dx)for dx in (-24,0,24)]
# Only the longitudinal fraction is constrained in this relaxation. Each dx expands to nine lateral/moment cases.
count=9*sum(x>=0 for x in a)
q=next(r for r in load('limits')if floats(r,'dr h slope r floor lip')==[1,12.7,.02,75,.8,.65])
assert count==int(q['idealFree']) and int(q['beam40'])==0
print('2% 12.7 mm trailing lip axle-only margin N, upper bound count/27',list(map(lambda x:round(x,2),a)),count)

