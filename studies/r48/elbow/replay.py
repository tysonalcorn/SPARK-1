"""R48. Run python3 -B elbow/replay.py from review root. Digital calculations only."""
import math,io,csv,hashlib,zipfile,pathlib,collections
def frozen(tag,sha,folder):
    raw=pathlib.Path(f'inputs/SPARK-1-{tag}-review.zip').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==sha
    archive=zipfile.ZipFile(io.BytesIO(raw))
    def read(table):
        return list(csv.DictReader(io.StringIO(archive.read(folder+'/results/'+table+'.csv').decode())))
    return read
g=frozen('G44','c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a','studies/g44')
ee=frozen('EE44','96e95b665e89e71b0fbdd637da76c03a51a22950ce49ada5db1825ebdaf15fd1','hardware/electrical/ee44')
errors=[]
for level in ['planning','adverse']:
    parts=[]
    for r in g('arm_mass'):
        if r['elbow']!='80' or r['estimate']!=level:continue
        m=float(r['mass_kg'])
        x=float(r['local_x'])
        if r['id']=='elbow_cowl':
            m=max(m,1.27e-6*sum(float(y['mm3']) for y in g('cowl_palm') if y['id'].startswith('cuff')))
        elif r['id']=='forearm_skin':
            x=169
            m=max(m,(77.95811+4*1.66928+2*5.78229)/1000)
        parts.append((int(r['link']),m,complex(x,float(r['local_z']))))
    for r in g('cheek'):
        if r['id']=='adapter':continue
        cheek=r['id']=='cheek'
        parts.append((2,float(r['mm3'])*(1.27 if cheek else 7.85)*1e-6,100 if cheek else 50))
    print(level,'kg total and moving',sum(m for k,m,d in parts),sum(m for k,m,d in parts if k>=0))
    peak=collections.defaultdict(list)
    for r in g('final_tasks'):
        t=r['task']
        if r['estimate']!=level or t not in ('pull','pull_down','harder','tray','level'):continue
        a,m=float(r['n']),float(r['payload'])
        if t in ('tray','level'):
            x,z=[(265,516),(265,551),(265,601),(325,660),(385,730),(420,790),(475,836)][int(a)] if t=='tray' else (781,930)
            p=-1j if t=='tray' else 1
            h=v=0
            acc=.3
        else:
            angle=math.radians(a)
            x=680-49/math.cos(angle)-735*math.tan(angle)
            z,p,h,v,acc=1016,1,22.2*math.cos(angle),{'pull':0,'pull_down':5,'harder':10}[t],0
        # Elbow from intersection of two circles. Distances in mm.
        tcp=complex(x,z)
        s=complex(-12.6,930)
        w=tcp-174*p+(7j if p==-1j else 0)
        u=(w-s)/abs(w-s)
        f=(abs(w-s)**2+315**2-305**2)/(2*abs(w-s))
        e=s+u*complex(f,-math.sqrt(315**2-f*f))
        pivots=[s,e,w]
        axes=[(e-s)/315,(w-e)/305,p]
        j='SEW'.index(r['joint'])
        ref=pivots[j]
        items=[(mass,pivots[k]+axes[k]*offset-ref) for k,mass,offset in parts if k>=j]
        d=tcp-ref
        def torque(M):
            line=items+[(M,d)]
            grav=abs(sum(mm*dd.real for mm,dd in line))*9.80665/1000
            load=(sum(mm*abs(dd) for mm,dd in line)*acc+abs(d.imag)*h+abs(d.real)*v)/1000
            return 1.5*(grav+load),9*grav
        T,drop=torque(m)
        errors.append(max(abs(T-float(r['demand'])),abs(drop-float(r['arrest_5plus1_Nm']))))
        if j<2 and (m>=.25 or not m):
            plus=torque(m+.1)[0]
            peak[t,m,j].append((T,drop,(30-T)*100/(plus-T),plus))
    print('case, peak S E and S arrest Nm, limiting additional tip grams to 30 Nm (negative = remove), shoulder fails unmodified and with +100g, poses')
    for (t,m,j),rows in peak.items():
        if j:continue
        print(t,m,round(max(x[0] for x in rows),4),round(max(x[0] for x in peak[t,m,1]),4),round(max(x[1] for x in rows),4),round(min(x[2] for x in rows),2),sum(x[0]>30 for x in rows),sum(x[3]>30 for x in rows),len(rows))
print(len(errors),'joint rows, max abs discrepancy Nm',max(errors))
assert len(errors)==810 and max(errors)<.00001
phases=[r for r in ee('separate-phases') if r['case']=='guarded' and r['profile']=='cpu']
seconds=sum(float(r['seconds']) for r in phases if r['phase'] in ('door contact','extra contact','door wait','door sill','door path','button'))
print('118W scheduled interaction hours, fraction',seconds/3600,seconds/sum(float(r['seconds']) for r in phases))
for r in ee('concurrency'):
    if r['index']!='0' and r['source']=='cpu' and r['arm_W']=='240':
        cap=240+.82*(480-float(r['regulated_including_overhead']))
        print('thermal index, max arm W at 40V floor, equivalent 48V DC A',r['index'],cap,cap/48)
print('two 80s at rated torque and 2000 motor rpm, ideal total output W',60*2000*math.pi/(30*101))
print('same plus 5Nm wrist, ideal W',65*2000*math.pi/(30*101))

