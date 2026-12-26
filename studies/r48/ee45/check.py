"""R48 numerical checks. Run python3 -B ee45/check.py at review root."""
import math,csv,io,hashlib,pathlib,zipfile
def archive(label,digest,root):
    raw=pathlib.Path(f'inputs/SPARK-1-{label}-review.zip').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==digest
    z=zipfile.ZipFile(io.BytesIO(raw))
    def read(name):
        return list(csv.DictReader(io.StringIO(z.read(root+name+'.csv').decode())))
    return read
a=archive('EE45','535e6a62d65419dc3532c05a359675b60748874f2689ae38bfd697bd54362073','hardware/electrical/ee45/results/')
b=archive('EE44','96e95b665e89e71b0fbdd637da76c03a51a22950ce49ada5db1825ebdaf15fd1','hardware/electrical/ee44/results/')
g=archive('G44','c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a','studies/g44/results/')
l=archive('L22','9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb','')
errors=[]
def compare(r,field,val):
    errors.append(abs(val-float(r[field])))
    assert errors[-1]<1e-5,(field,r[field],val)
moments={}
for r in g('final_tasks'):
    k=r['estimate'],r['task'],float(r['payload']),r['joint']
    moments[k]=max(float(r['demand']),moments.get(k,0))
arm={}
for r in a('arm'):
    k=r['condition'],r['task'],float(r['load'])
    speed=float(r['speed'])
    inp=18
    for axis in 'SEW':
        K,R=(.05,1.96) if axis=='W' else (.096,.33)
        torque=moments[k+(axis,)]
        amps=torque/(52.52*K)
        inp+=(speed*torque/.52+3.9*R*amps**2)/.85
        compare(r,axis+'_A',amps)
    arm[k+(speed,)]=inp
    compare(r,'supply48_W',inp)
    if k[1]=='pull_down' and speed:
        print('pull +5 N',k[0],'shoulder A, aggregated W incl grip',r['S_A'],inp+12)
print(len(arm),'G44 combined torque envelope cases')
ph={r['phase']:r for r in b('phase') if r['case']=='guarded'}
segments=[]
for r in b('separate-phases'):
    if r['case']!='guarded' or r['profile']!='independent':continue
    name=r['phase']
    sec=float(r['seconds'])
    move=sec if name in ('moving scan','moving revisit') else float(r['yaw_s'])
    if move:segments.append((name,move,True))
    if move<sec:segments.append((name,sec-move,False))
assert len(ph)==25 and float(ph['moving scan']['seconds'])==24*150 and float(ph['restart']['seconds'])==111*30
print('route minutes, yaw seconds',sum(s for n,s,y in segments)/60,sum(s*y for n,s,y in segments))
hold={'request':1.65,'level':.15}
for r in l('balance-yaw'):
    if r['mode'] in ('model','future_38kg70mm') and (r['grade_deg'],r['lateral_m_s2'],r['extra_Nm'])==('10','0.5','0.15'):
        hold['grade' if r['mode']=='model' else 'future']=float(r['torque_Nm'])
def voltage(w):
    return .5*(41.8+math.sqrt(41.8**2-.6*w))
def motor(stress,moving,load):
    k,R,eta=(.2421,.9140945,.85) if stress else (.269,.67969,.87)
    return (1.5*R*((1.65 if moving else load)/k)**2+moving*1.65*math.pi/6)/eta
def panel(w,stress):
    if stress:return max(w+9,w/.82)
    pts=(.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365)
    if w<46.08:return w+46.08/7
    x=min(w/46.08,10)-1
    i=min(int(x),8)
    return w/(pts[i]+(x-i)*(pts[i+1]-pts[i]))
budget=1920*.75*.8
def run(stress,level,split,idle=0,noyaw=False):
    energy=extra=0
    low=42
    for name,s,yaw in segments:
        p=ph[name]
        axes=float(p['arm48'])
        grip=12 if axes==118 else 0
        if grip:
            estimate='adverse' if stress else 'planning'
            task='button' if name=='button' else 'pull_down'
            axes=max(106,arm[estimate,task,0,.25],168 if stress else 0)
        elif not axes:axes=30 if stress else idle
        inp=panel(axes+2+(0 if noyaw else motor(stress,yaw,hold[level])),stress)
        hc=(float(p['head5'])/(.78 if stress else .86)+float(p['safety'])+grip)/(.81 if stress else .87)
        body=float(p['body5'])/(.80 if stress else .86)
        watts=inp+hc+(10 if stress else 5)+(0 if split else body)
        v=voltage(watts)
        low=min(v,low)
        energy+=watts*42/v*s/3600
        if split:extra+=(1+body)*42/voltage(1+body)*s/3600
    return budget-energy,low,extra
for r in a('mission'):
    if r['variant']!='panel' or r['path']!='target':continue
    values=run(r['profile']=='stress',r['hold'],int(r['separate']))
    for field,value in zip(('N40_margin','min_V','N10_Wh'),values):
        compare(r,field,value)
    if r['hold'] in ('grade','future'):print(r['profile'],r['hold'],'split',r['separate'],'N40 Wh margin, low V, N10 Wh used',*values)
for stand in ('grade','future'):
    print('warm',stand,'single 18 W idle margin and theoretical zero yaw motor margin Wh',run(False,stand,0,idle=18)[0],run(False,stand,0,noyaw=True)[0])
for r in a('peak'):
    if r['path']!='target' or r['topology']!='panel':continue
    stress=r['mode']=='stress'
    h=(53.78/.78+49+12)/.81+10+54/.80*(1-int(r['split']))
    m=motor(stress,True,0)
    watts=h+(float(r['arm_W'])+2+m)/.82
    compare(r,'terminal_V',voltage(watts))
    if r['arm_W']=='240':
        print('peak',r['mode'],'split',r['split'],'W, V, max R ohms, max arm W at 40V',watts,voltage(watts),72/watts,.82*(480-h)-2-m)
print('max discrepancy',max(errors),'checks',len(errors))


hold['zero']=0
print('warm single no stationary torque, normal yaw Wh margin',run(False,'zero',0)[0])
for reason,stand in [('operating geometry','grade'),('adverse balance','future')]:
    saved=run(False,'zero',0)[0]-run(False,stand,0)[0]
    print(reason,'Wh from removing stationary torque only',saved)
# Restricted sensitivity. Keep all optics, communications, travel, reserve and arm time unchanged.
# Bisect the common moving torque that would exhaust the N40 budget.
original=motor
for level in ['grade','future','zero']:
    lo,hi=0,1.65
    for _ in range(44):
        trial=(lo+hi)/2
        def motor(stress,moving,load):
            if not moving:return original(stress,False,load)
            return (1.5*.67969*(trial/.269)**2+trial*math.pi/6)/.87
        if run(False,level,0)[0]>=0:lo=trial
        else:hi=trial
    motor=original
    print(level,'max constant moving torque Nm at 5 rpm with positive dispatch margin, zero if infeasible',lo)
    def motor(stress,moving,load):
        return 0 if moving else original(stress,False,load)
    print('margin Wh when moving torque set to zero',run(False,level,0)[0])
    motor=original

