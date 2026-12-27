"""C37 alternatives only. Rigid stop under unidirectional fault. No rated stop or safety credit."""
import csv,sys,math
from pathlib import Path
from collections import Counter
p=Path(sys.argv[1])
def table(k):return list(csv.DictReader((p/(k+'37.csv')).open()))
def nums(r,k):return [float(r[i])for i in k.split()]
D=table('delta')
for r in D:
    rho,v,b,m,d=nums(r,'density mm3 base gross_g delta_g')
    assert abs(v*rho/1000-m)<.001 and abs((v-b)*rho/1000-d)<.001
print('C37 increment g, added modeled pieces',round(sum(float(r['delta_g']) for r in D),4),sum(int(r['delta_count'])for r in D))
b=next(r for r in table('body') if r['host']=='S54'and r['pose']=='park_test'and r['wd']=='5')
print('C37 head, S54 host and EE58 alternative kg',*[round(x,5)for x in nums(b,'head kg ee58')])
for k in ['axis','seat','braking']:
    a=table(k)
    print(k,len(a),'rows with blocks',sum(int(r['blocks'])>0 for r in a))
a=table('withdraw_split')
print('sampled exits',len(a),sum(int(r['reached'])for r in a),'min nominal gap mm',round(min(float(r['min'])for r in a),3))
a=table('backing')
print('backing collisions by d mm',dict(Counter(r['d']for r in a if int(r['hits']))),'of',len(a))
print('engagement mm minimum',round(min(float(r['credited_if_limits_hold'])for r in table('thread')),4))
E={(r['share'],r['model']):r for r in table('events')}
for k,r in E.items():
    m,t=nums(r,'moment assist')
    assert abs(t-4.5*9.81*2**.5*m*.001)<1e-8
for r in table('deadline'):
    s,m=r['share'],r['model']
    J,T=nums(E[s,m],'J assist')
    w,A,B=nums(r,'rate drive brake')
    w*=math.pi/30
    T+=A
    def travel(t):
        if T>=B:return math.inf
        v=w+t*T/J
        return (v+w)*t/2 + .5*J*v*v/(B-T)
    if r['latest']:
        assert abs(math.degrees(travel(float(r['latest'])/1000))-10)<1e-7
    else:assert math.degrees(travel(0))>=10
    if s=='0.5'and m in ['challenge','build']and r['rate']=='0.5'and B==6 and A in [4.95,.5]:
        print('ideal 6Nm',m,'drive Nm',A,'total Nm',round(T,4),'latest onset ms',round(float(r['latest']),4)if r['latest']else 'impossible')
def coast(J,w,T,A,B,cut,lag,rise):
    # Superpose torque steps and cancelling ramps, integrate twice in closed form.
    def state(t,order):
        def moment(at,j):return max(t-at,0)**j/math.factorial(j)
        return (w if order==1 else w*t)+((T+A)*moment(0,order)-A*moment(cut,order)-B*(moment(lag,order+1)-moment(lag+rise,order+1))/rise)/J
    if state(10,1)>0:return None
    lo,hi=0,10
    for _ in range(50):
        t=(lo+hi)/2
        if state(t,1)>0:lo=t
        else:hi=t
    return math.degrees(state(hi,2))
for r in table('dynamic'):
    if r['share']!='0.5'or r['model']!='challenge'or r['rpm']!='0.5'or r['lag']!='28' or r['brake']!='6.0':continue
    x=coast(*nums(E['0.5','challenge'],'J'),math.pi/60,float(E['0.5','challenge']['assist']),*nums(r,'drive brake'),float(r['trip_ms']or 10000)/1000,.028,.010)
    assert (not r['angle']and x is None) or abs(float(r['angle'])-x)<.00001
    if r['trip_ms']!='8':print('ramp',r['drive'],r['trip_ms']or 'uncut','deg',round(x,5)if x else 'no stop')
a=table('inertial')
for r in a:
    J,T=nums(E[r['share'],'challenge'],'J assist')
    m,d,t,A,B,w=nums(r,'kg ring_extra_mm lag_s drive brake rpm')
    J+=m/2*((.8*.091)**2+.028**2)
    T+=m*(d+1)*.001*4.5*9.81*2**.5
    x=coast(J,w*math.pi/30,T,A,B,float(r['cut_s']or 10),t,.01)
    assert (not r['angle']and x is None) or abs(float(r['angle'])-x)<.0001
print('additional ring stress cases exceeding 10 deg',sum(int(r['exceeds10']) for r in a),'of',len(a))
for k in ('KEB770','Cobot90','BXR','RSV'):
    rows=[r for r in table('supply')if r['sku']==k]
    print(k,'minimum pickup W', round(min(float(r['pick'])for r in rows),3),'run cases over 25',sum(float(r['run'])>25 for r in rows),'of',len(rows))



# Continuous load azimuth. Equal axial spring stiffness, signed reactions, no preload.
# Four supports on a rectangle +/-a, +/-b. With one gone, two are determined
# individually by force/moment, with the opposite one in pure moment.
a,b=[95.5*v/math.hypot(62,116) for v in (62,116)]
out=[]
for r in table('arrest'):
    event=E[r['share'],r['model']]
    F,M=nums(event,'axial tilt')
    M*=1000
    if r['lost']=='-1':peak=F/4+M/4*math.hypot(1/a,1/b)
    else:peak=max(F/2+M/(2*min(a,b)),M/2*math.hypot(1/a,1/b))
    upper=peak*2*(1+.7/.5)
    err=upper-float(r['peak_abs_N'])
    assert -.0001<err<.2, (r,upper)
    out.append((upper,r['share'],r['model'],err))
print('all-azimuth upper N, share, model, max sample difference',round(max(out)[0],4),*max(out)[1:3],round(max(k[3] for k in out),6))
for tr in [.013,10]:
    for dr in [.5,1.96133]:
        for rev in [.5,5.4]:
            row=E['0.5','challenge']
            J,T=nums(row,'J assist')
            ar=[coast(j,rev*math.pi/30,T,dr,6,tr,.033,.010)for j in (J,J+.25*.17**2)]
            print('trip',tr if tr<1 else 'none','drive',dr,'rpm',rev,'deg, base and translated point inertia',*[round(v,4)if v else 'unbounded'for v in ar])

