"""R48, independent numerical checks only. Run python3 -B power/check.py from the review root."""
import io, zipfile, csv, hashlib, math, pathlib

def frozen(tag, digest):
    raw = pathlib.Path(f"inputs/SPARK-1-{tag}-review.zip").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    return zipfile.ZipFile(io.BytesIO(raw))

E = frozen('EE44','96e95b665e89e71b0fbdd637da76c03a51a22950ce49ada5db1825ebdaf15fd1')
L = frozen('L22','9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb')
path = 'hardware/electrical/ee44/results/'
assert L.read('ee44-yaw.csv') == E.read(path+'yaw-hold.csv')
def data(name,z=E):
    return list(csv.DictReader(io.StringIO(z.read((path if z is E else '')+name+'.csv').decode())))
loads = data('loads')
route = [(r['phase'],float(r['seconds']),float(r['yaw_s'])) for r in data('separate-phases') if r['case']=='guarded' and r['profile']=='cpu']
assert len(route)==25
def rails(mode):
    def output(dom):
        return sum(float(r[mode+'_W']) for r in loads if r['domain']==dom)
    return (output('5'),output('5h'),output('24'),sum(float(r[mode+'_W']) for r in loads[:2]))
def thermal(idx):
    temp,scale,kt,eff = [(25,1,.301,.90),(85,1,.269,.87),(85,1.1,.2421,.85),(155,1.1,.2421,.85)][idx]
    per_amp2 = 1.5*.55*scale*(1+.00393*(temp-25))/eff
    return kt,per_amp2,per_amp2*(1.65/kt)**2+1.65*math.pi/(6*eff)
def voltage(P,source=41.8,R=.15):
    return (source+math.sqrt(source**2-4*R*P))/2
def moving(name):
    return name not in {'localize','door wait','quality check','ride and wait','hold','yield','review','authorized export','isolate'}
dispatch = .6*1920
hours = sum(t for _,t,_ in route)/3600
base = 42*hours+61*sum(t for n,t,_ in route if moving(n))/3600
oem = .60*44.8*29.4
def replay(idx,amps,mode='scan_and_interaction',cpu=True):
    k,stand,turn = thermal(idx)
    wh,aux,low = 0,0,42
    harsh = mode=='adverse'
    for name,t,guarded in route:
        scan = name in ('moving scan','moving revisit')
        band = 'scan' if scan else 'park' if name in ('review','hold','isolate') else 'export' if name=='authorized export' else 'travel'
        body,head,safety,pi = rails(band)
        s = {'guarded':guarded,'scan_yaw':t if scan else 0,'scan_and_interaction':t if scan else guarded,'adverse':t*moving(name)}[mode]
        twenty_four = safety+head/(.78 if harsh else .86)
        arm = 2
        if name in ('door contact','extra contact','button','door path','door sill','door wait'):
            arm += 180 if harsh else 118
        if name in ('start','restart'):
            arm = (170 if name=='start' else 240)-body-twenty_four
        if cpu:
            aux += t*(1+pi/.82)/3600
            body -= pi
        fixed = body/.8+twenty_four/.81+10 if harsh else body/.86+twenty_four/.87+5
        for dt,yaw in [(s,turn),(t-s,stand*amps**2)]:
            if dt<=0:
                continue
            p = fixed + (arm+yaw)/(.82 if harsh else .88)
            v = voltage(p)
            low = min(v,low)
            wh += 42*(p/v)*dt/3600
    return dispatch-wh,oem-base-aux,low
def limit(idx,mode,cpu):
    lo,hi = 0,10
    for _ in range(42):
        trial = (lo+hi)/2
        if replay(idx,trial,mode,cpu)[0]>=0:
            lo = trial
        else:
            hi = trial
    return lo
rows = data('yaw-hold')
errors=[]
limits={}
for r in rows:
    i,m,c = int(r['index']),r['case'],r['source']=='cpu'
    a,b,v = replay(i,float(r['stationary_Arms']),m,c)
    if (i,m,c) not in limits:
        limits[i,m,c]=limit(i,m,c)
    for f,res in [('N40_margin',a),('OEM_adverse_margin',b),('min_pack_V',v),('energy_limit_stationary_A',limits[i,m,c])]:
        errors.append((abs(res-float(r[f])),f,res,r[f],i,m,c))
print('rows',len(rows),'maximum absolute errors grouped by field')
for field in sorted(set(v[1] for v in errors)):
    print(max(v for v in errors if v[1]==field))
print('Minutes, traction Wh, accessory Wh, residual OEM Wh, break-even extra source efficiency')
resid = replay(1,0)[1]
print(hours*60,base,oem-base-resid,resid,1-resid/(oem-base))
print('N40 margin Wh split / no split / 3A / adverse split')
print(replay(1,0)[0],replay(1,0,cpu=False)[0],replay(1,3)[0],replay(1,0,'adverse')[0])
print('Scan and interaction torque cross-check')
for i in (1,2,3):
    k = thermal(i)[0]
    mx = limits[i,'scan_and_interaction',True]
    print(f'index {i}, zero-hold margin {replay(i,0)[0]:.3f} Wh, ceiling {mx:.5f} A, {mx*k:.5f} Nm (zero denotes infeasible)')
    for r in data('balance-yaw',L):
        if (r['grade_deg'],r['lateral_m_s2'],r['extra_Nm'])!=('10','0.5','0.15'):
            continue
        torque = float(r['eccentric_kg_m'])*(9.80665*math.sin(math.radians(10))+.5)+.15
        assert abs(torque-float(r['torque_Nm']))<1e-8
        margin = replay(i,torque/k)[0]
        print(f"{r['mode']} {torque/k:.4f} A, {margin:.3f} Wh, {margin/hours:.3f} W source headroom")
print('Converter demand W body scan, peak, peak CPU isolated')
print(rails('scan')[0],rails('challenge')[0],rails('challenge')[3])
p_errors = []
for r in data('concurrency'):
    i = int(r['index'])
    body,head,safety,pi = rails('challenge')
    y = thermal(i)[2]
    if r['source']=='cpu':
        body -= pi
    overhead = 10+body/.80+(safety+head/.78)/.81
    load = overhead+(2+float(r['arm_W'])+y)/.82
    v = voltage(load)
    p_errors.extend([abs(load-float(r['regulated_including_overhead'])),abs(v-float(r['target_V'])),abs(voltage(load,41,.35)-float(r['old_V']))])
    if i==1 and r['source']=='cpu' and r['arm_W']=='240':
        print('Peak W, V, A, required OCV, max R at OCV42, allowed arm W')
        print(load,v,load/v,40.2+.15*load/40,1.8*40/load,(480-overhead)*.82-2-y)
print('concurrency rows',len(p_errors)//3,'max abs error',max(p_errors))
assert len(rows)==108 and len(p_errors)==72 and max(p_errors)<1e-5 and max(errors)[0]<1e-4

for file in ('mass','thermal','head-limits'):
    digest = hashlib.sha256(L.read(file+'.csv')).hexdigest()
    assert digest in E.read('hardware/electrical/ee44/evidence.md').decode()
    print(file,'matches EE44 provisional SHA256',digest)
print('OEM margin with 85 percent intermediate supply',oem-base-(oem-base-resid)/.85)
print('Converter input for Pi and SSD W',1+rails('challenge')[3]/.82)
print('Peak arm allowance W at 40 V floor, CPU split, by thermal index')
for idx in range(1,4):
    b5,h5,s24,pc = rails('challenge')
    pcost = 10+(b5-pc)/.80+(s24+h5/.78)/.81
    print(idx,(480-pcost)*.82-2-thermal(idx)[2])
print('Height conflict mm between imperial and metric nominal, minimum interval gap',142-5.3*25.4,140-5.4*25.4)

