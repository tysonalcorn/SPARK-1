"""Passive brake fit screen and quasi-static eccentric torque. No drive commands."""
import csv,math
def read(n):return list(csv.DictReader(open(n+'.csv')))
def save(n,x):
    with open(n+'.csv','w')as f:
        w=csv.DictWriter(f,list(x[0]),lineterminator='\n');w.writeheader();w.writerows(x)
A={r['id']:r for r in read('centres')}
b={r['id']:r['group']for r in read('L21-mass')}
m=[A[q['id']]for q in read('mass') if q['scope']=='vehicle rotating'or b.get(q['id'])in('upper','spinning crown')or q['id'].startswith('split')]
kg=sum(float(x['g']) for x in m)/1000
mx,my,mz=[sum(float(q['g'])*float(q[n])for q in m)/1e6 for n in 'xyz']
e=math.hypot(mx,my)
print(len(m),kg,'eccentric mass kgm',e,'balance g at R130',e/.13*1000)
profile=[r for r in read('ee44-yaw')if r['case']=='scan_and_interaction'and r['source']=='cpu'and r['index']=='1']
assert len(profile)==6
tim=float(profile[0]['yaw_s']);margin=float(profile[0]['N40_margin'])
out=[]
for size,od,id,length,pcd,tau,kg0,peak,watts in [(60,68,29,18.35,34,1.4,.26,42.6,4.7),(70,78,29,20.9,34,2.7,.43,53.4,5.9),(80,88,33,20.9,40,4,.52,60.6,6.7),(90,98,40,21.9,47,6,.67,71.6,8),(100,108,47,22.4,54,9,.81,83.4,9.3)]:
    for cycle in [0,120,500]:
        q=(watts*tim+(peak-watts)*.25*cycle)/3600
        out.append(dict(size=size,nominal_Nm=tau,at_100_Nm=.8*tau,at_120_Nm=.7*tau,kg=kg0,extra_release_cycles=cycle,outer=od,driver_id=id,L=length,M=pcd,spool_radial=(id-46.88)/2,case_radial=(94.16-od)/2,mechanical_axial=23.01-length,overexcite_W=peak,released_W=watts,coil_Wh=q,budget_left_Wh=margin-q/.8,release=0))
save('brake',out)
data=[]
for mode,e1 in [('model',e),('future_38kg70mm',3.8*.070711),('target_38kg10mm',3.8*.010)]:
    for grade in [0,5,10,20]:
        for acc in [0,.5,1,2]:
            M=e1*(9.80665*math.sin(math.radians(grade))+acc)
            for parasitic in [0,.15,.45]:
                tau=M+parasitic;i=tau/.269
                data.append(dict(mode=mode,eccentric_kg_m=e1,grade_deg=grade,lateral_m_s2=acc,load_Nm=M,extra_Nm=parasitic,torque_Nm=tau,A=i,cu_W=1.5*.67969*i**2,drive_W=1.5*.67969*i**2/.87,below_energy_intersection=int(i<float(profile[0]['energy_limit_stationary_A'])),release=0))
save('balance-yaw',data)
for r in data:
    if r['grade_deg']==10 and r['lateral_m_s2']==.5 and r['extra_Nm']==.15:print(r['mode'],r['torque_Nm'],r['A'],r['drive_W'])
