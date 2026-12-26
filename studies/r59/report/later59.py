"""Independent L35 bounded replay and additional stop timing sensitivity. Run from studies/r59."""
from pathlib import Path
import csv,math
def read(n):return list(csv.DictReader((Path('L35')/(n+'.csv')).open()))
def get(n,**kwargs):
    r,=[r for r in read(n)if all(r[k]==str(v)for k,v in kwargs.items())]
    return r
def near(a,b):assert abs(float(a)-float(b))<1.e-6,(a,b)
M={r['model']:float(r['kg'])for r in read('mass35')}
park=get('systems35',pose='park_test',model='F34',wheel=5)
near(park['kg'],107.82420801)
for model in ['light','trimmed']:
    link=M[model+'_link']
    near(link,M[model+'_CAD']+.28)
    v=float(park['kg'])-M['F34']+link
    near(v,get('systems35',pose='park_test',wheel=5,model=model+'_link')['kg'])
    print(model,'with link %.6f kg, vehicle %.6f, without 367g credit %.6f'%(link,v,v+.367))
    poses=[r for r in read('inertia35') if r['model']==model and r['share']=='0.5']
    assert len(poses)==25
    for a in poses:near(math.hypot(float(a['x']),float(a['y']))*float(a['kg']),a['moment'])
    neutral,=[r for r in poses if r['az']==r['el']=='0']
    J=min(float(r['J'])for r in poses)
    mass=float(neutral['kg'])
    print('  nominal offset %.4f, worst eye %.4f mm, lower inertia %.7f kg m2'%(float(neutral['e']),max(float(r['e']) for r in poses),J))
    for case,dm,radius,error in [('build',.05,120,.5),('challenge',.25,170,1)]:
        mom=max(float(r['moment'])for r in poses)+dm*radius+(mass+dm)*error+1.1152
        tau=mom*.001*math.hypot(4.5,4.5)*9.81
        row=get('bear35',model=model,share=.5,case=case)
        near(tau,row['T'])
        theta=math.pi/18;w=math.pi/60
        for cap in [2.2,4.95]:
            assist=tau+cap
            # Brake work must absorb initial kinetic energy and total fault work over 10 degrees.
            work=.5*J*w*w+assist*theta
            b=theta-.03*w-.5*assist*.03**2/J
            need=work/b if b>0 else math.inf
            rr=get('independent35',model=model,case=case,cap=cap,ms=30)
            if math.isfinite(need):near(need,rr['required'])
            else:assert not rr['required']
            budget=theta-work/6
            delay=(math.sqrt(w*w+2*assist*budget/J)-w)*J/assist*1000 if budget>0 else None
            Jc=J+dm*(radius/1000)**2
            bc=theta-.03*w-.5*assist*.03**2/Jc
            print(' ',case,'cap',cap,'need %.4f, with point inertia %.4f N m, latest ideal 6 N m step'%(need,(.5*Jc*w*w+assist*theta)/bc if bc>0 else math.inf),('%.3f ms'%delay)if delay else 'impossible even at zero delay')
        # Solve the maximum sustained drive assist allowed by a step brake with a 30 ms dead time.
        limit=(6*(theta-.03*w)-.5*J*w*w)/(theta+3*.03**2/J)-tau
        print('  at 30 ms maximum drive term %.4f N m'%limit)
E=41.40565109;R=.08625
fixed=float(get('pulse35',tag='F34',event='run')['inputW'])
for temp,ctrl,eta,T in [(80,3.5,.85,1.65),(100,5,.8,.5)]:
    tag=str(temp)+'C_'+str(T)
    kt=.129*(.9 if temp==100 else 1)
    cu=1.5*.126*(T/kt)**2*(1+.00393*(temp-20))*(1.1 if temp==100 else .5)
    p=(ctrl+(cu+T*math.pi/60)/.85+8/.9)/eta
    release=(ctrl+71.6/.9)/eta
    both=release+p-(ctrl+8/.9)/eta
    u=get('upper35',model=tag)
    near(p,u['active48']);near(both,u['pickup_overlap'])
    for event,d in [('run',p),('pickup',release),('overlap',both)]:
        power=fixed+d+max(3.36,d/.84-d)
        v=(E+math.sqrt(E*E-4*R*power))*.5
        r=get('pulse35',tag=tag,event=event)
        near(v,r['V']);near(power,r['inputW'])
        print(tag,event,'branch %.3f W rail %.4f V margin to 40.5 V %.4f V'%(d,v,v-40.5))
    print('140 ms excess energy relative to 25 W overlap %.3f J'%((both-25)*.14))
for stage in ['bit','closed']:
    a=[r for r in read('bits35') if r['stage']==stage];print(stage,sum(int(i['blocks'])>0 for i in a),'of',len(a),'blocked')
print('No brake or battery selected. This calculation is conditional on L35 geometry and electrical assumptions.')

